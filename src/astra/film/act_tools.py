"""One local stdio tool server per Codex act. Only the act source is editable."""

import base64
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from . import acts, film_render
from .render import resolve_inside
from .stages import STAGES


@dataclass
class ActSession:
    """The SDK resumes this thread on harness rejections within one act."""
    work: Path
    thread_id: str | None = None

    def server_config(self):
        # -I keeps generated Python in the act directory off the server's import path.
        root = Path(__file__).resolve().parents[2]
        start = (f"import sys; sys.path.insert(0, {str(root)!r}); "
                 "from astra.film.act_tools import main; main()")
        return dict(command=sys.executable, args=['-I', '-c', start, str(self.work.resolve())],
                    tool_timeout_sec=1200, startup_timeout_sec=60, required=True)


def make_server(work: Path):
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ImageContent, ToolAnnotations

    work = work.resolve()
    plan = acts.load_plan(work.parent.parent)
    act = next(a for a in plan.acts if a.name == work.name)
    server = MCPServer('film')
    source = work / f'{act.name}.py'
    readable = {source, work/'draft.py', work/'mythos_kit.py', work/'astra_kit.py'}
    readable.update(work/'dossier'/s.artifact for s in STAGES)
    frames = set()
    video = None
    local = ToolAnnotations(open_world_hint=False, destructive_hint=False)
    read_only = ToolAnnotations(open_world_hint=False, read_only_hint=True)

    @server.tool(name='Read', annotations=read_only, structured_output=False)
    def read(file_path: str):
        """Read the kit, dossier, current act, draft driver or an extracted PNG."""
        path = resolve_inside(work, file_path)
        if path in frames:
            return [ImageContent(data=base64.b64encode(path.read_bytes()).decode(),
                                 mime_type='image/png')]
        if path not in readable:
            raise ToolError('Only the act, kit, draft, dossier and extracted frames are readable')
        return path.read_text(encoding='utf8')

    def check_target(file_path):
        if resolve_inside(work, file_path) != source:
            raise ToolError(f'Only {source.name} can be edited')

    @server.tool(name='Write', annotations=local)
    def write(file_path: str, content: str) -> str:
        """Write the complete Python source for this act only."""
        nonlocal video
        check_target(file_path)
        video = None
        temp = work / f'.{uuid4().hex}.tmp'
        temp.write_text(content, encoding='utf8')
        temp.replace(source)
        return f'Wrote {source.name}. Call render_draft to check it.'

    @server.tool(name='Edit', annotations=local)
    def edit(file_path: str, old_string: str, new_string: str) -> str:
        """Replace a unique snippet in this act only."""
        check_target(file_path)
        text = source.read_text(encoding='utf8')
        if not old_string or text.count(old_string) != 1:
            raise ToolError('old_string must identify exactly one snippet')
        return write(file_path, text.replace(old_string, new_string))

    @server.tool(annotations=local)
    def render_draft() -> str:
        """Check and render the current act alone at 854x480 and 15 fps."""
        nonlocal video
        video = None
        check_target(source.name)
        errors = acts.check_act_source(act, source.read_text(encoding='utf8'))
        if errors:
            return 'Static check failed:\n' + '\n'.join(errors[:30])
        run = film_render.render_draft(work, scene_file='draft.py', scene_name='Draft',
                                       timeout=900)
        if run.exit_code or not run.video:
            return 'Draft render failed:\n' + run.tail(6000)
        video = run.video
        offset = film_render.SETUP_FRAMES / film_render.DRAFT_FPS
        duration = film_render.probe(video).duration_s
        return (f'Draft duration {duration:.2f} s, budget {act.seconds + offset:.2f} s. '
                f'Video time = act clock + {offset:.2f} s. Call extract_frames and Read each PNG.')

    @server.tool(annotations=local)
    def extract_frames(times: list[float]) -> str:
        """Extract up to 16 PNGs at selected times in seconds in the latest draft."""
        if video is None:
            raise ToolError('Render the current source with render_draft first')
        if not 1 <= len(times) <= 16 or any(not math.isfinite(t) or t < 0 for t in times):
            raise ToolError('Supply 1 to 16 finite nonnegative times')
        out = resolve_inside(work, work/'draft_frames'/uuid4().hex)
        images = film_render.extract_frames(video, times, out)
        frames.update(path for _, path in images)
        return '\n'.join(f'{t:.2f}s -> {p.relative_to(work)}' for t, p in images) or 'No frames'

    return server


def main():
    make_server(Path(sys.argv[1])).run()
