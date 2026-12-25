# From a router to a film

The Sixth Expert used a measured contest rather than an imagined loss landscape. A Raspberry Pi 5 and an instrumented H200 selected five common experts but disagreed on the sixth. Why did eighth beat seventh? Keep the question visible through each change of scale.

## What the data must support

- IDs alone support ranks within the recorded order, replacements and set overlap. They do not give the unselected ranks, scores, gradients or an interpolated path.
- Model rows and continuous inputs are needed for derivatives. Use the gate immediately after the model's feed-forward input normalization. Each row of W is a learned gate row, not one of the large expert networks. Match weights, biases, layer, prefix, prefill schedule and build. Check the actual selector, clipping, tie rule, hash layers, shared experts, scaling, top-k and precision first.
- A public projection can support recomputation of the pictured slice, not recovery of the full vectors. Inspect reduced arrays for sensitivity before disclosure. Do not infer translation quality, learning, preference gradients or hardware causation from routing.

## Construct the plane

For the reference router only, z = W h, f(z) = sqrt(softplus(z)), s = f(z) + b. Bias affects the selection but not the unbiased mixture weights. g_i = sigmoid(z_i) W_i / (2 f(z_i)) is the input gradient of the smooth score at fixed weights. It is not a derivative through discrete top-k.

1. Compare the actual two selected sets. Let i leave and j enter. Put v = h1 - h0. At h0 compute the margin m = s_i - s_j and g = g_i - g_j. The first-order Euclidean estimate is m / ||g||. For a finite tie along a fixed direction, solve the nonlinear equation on that ray instead. Neither quantity is a proof of the globally closest surface.
2. Let n = -g / ||g||, dx = v·n, r = v - dx n, u = r / ||r||, dy = v·u. Fail on a vanished normal or span. Use a 1D plot if the displacement is parallel to the normal. Never add a fictitious second direction for looks.
3. Project every expert into [W_i·h0, W_i·n, W_i·u, b_i]. At normalized coordinates x,y plot height f(z0 + a dx x + c dy y) + b. Keep the same height transform for both sheets. The two horizontal spans are independent; disclose them. The corner (0,0) and (1,1) correspond to measured inputs. All intermediate points are calculated, not inference steps.
4. Compute the equal-score seam by bracketing the score difference across x at each y; do not draw a seam where no root is bracketed. Trace both heights on x = y = t. Bisect the sign change and reevaluate ALL scores at the tie. For one last-seat swap require precisely k-1 common experts above and no third expert tied. A grid is a diagnostic, not a proof of uniqueness. Check both predicted sets against recorded IDs and independent evidence.
5. Use `terminal` with `python -IB "$S/scripts/project.py" local.npz --k 6 --out local-slice.json` only for this law. Trusted NPZ keys: W (experts × coordinates), bias (experts), start and end (normalized router inputs). No pickles. Output is private by default. The script provides computed IDs, distances, the plane and tie, not the population or a film. Compare a centered directional finite difference with the analytic slope, and preserve any rounding differences between recorded scores and recomputed logits. For other routers, derive their own smooth score law first.

## Move the viewer through the evidence

- Use a consistent palette: near-black #0c0c0b, light #faf9f5, incumbent cyan #52d6cf, entrant amber #ffbf68, control salmon #ef7968. Book P052, captions Nimbus Sans, numerical labels DejaVu Sans Mono. Color belongs to the same object across cuts, not the winning rank.
- Reference order: 00:00 field of replacements → 00:26 six seats → 00:47 score → 01:11 normal → 01:44 sheets → 02:28 population → 03:02 direction and control. Seven acts, not six. The six JSON plans precede a single scene. The 47 shot beats are planning estimates; use the master for timing.
- Use stations 16 world units apart, rails between them, a camera that travels to the next object and screen-fixed captions. Put zoomable equations on the floor. Enter overhead at phi=0°, theta=-90°, dim other terms to 13%, zoom to the term identified by the dossier, hold and pull back. Use `move_camera`, not camera.animate. Batch repeated strokes into VMobject paths for Cairo. Clear old updaters and fixed captions at transitions.
- In act five, the two sets of 23 mesh lines use 45 path samples. Triangulation is not the observation. Show both colored sheets, their white seam, then two score tracks, then synchronized dots with a single ValueTracker. In the original, the first view made amber edge-on. The corrected (phi,theta,zoom) moves through (45,-116,.83), (58,-96,.95), (43,-79,.92), (39,-67,.88), (44,-73,.94) at the highlighted tie, then (54,-99,.91). Recheck sight lines whenever the data changes. Do not inherit these angles blindly.

## Reference acceptance numbers, not defaults

At position 16 (one-based), layer 16 (zero-based), the incumbent was E100, seventh E30, eighth E179. Their own finite normal-ray tie distances were 0.09786 for E30 and 0.08364 for E179. The diagonal interpolation t = 0.387952313 is a different, dimensionless result. Five of 256 experts were higher. This is before the sentence-specific content in trial 01-C1-t04.

123 positions × 40 learned layers yield 4,920 decisions; 1,139 instrumented differences are 1,238 replacements, not 1,238 changed decisions. The original GPU build differed from the Pi on 1,147 sets. The two GPU builds differed on 876. There were 252 cases with a nearest challenger below seventh. Only 117 complete paired positions support the directional reconstruction, 4,642 / 4,680 sets. One retrospectively selected prefix is not independent evidence of semantic knowledge. Never silently reuse these numbers for another run.
