// Minimal unmodified-llama.cpp (165d8a2f) cb_eval tap that runs the exact 43-layer
// INTELLECT-4 GGUF on a token sequence and dumps the final token's Layer-42 FFN input
// hyper-connection state (hc_attn_post-42, [4096, 4] F32), selected experts (ffn_moe_topk-42, [6] I32),
// normalized expert weights (ffn_moe_weights_norm-42 or ffn_moe_weights-42), and 129,280 output logits.

#include "llama.h"
#include "ggml-backend.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>

struct TapCapture {
    int32_t n_tokens = 1;
    std::vector<float> hc_attn_post_42;   // [4 * 4096] for final token
    std::vector<int32_t> moe_topk_42;     // [6] for final token
    bool got_hc = false;
    bool got_topk = false;
};

static bool eval_tap_cb(struct ggml_tensor * t, bool ask, void * user_data) {
    auto * cap = static_cast<TapCapture *>(user_data);
    const char * name = ggml_get_name(t);
    if (!name || !*name) {
        return true;
    }
    const bool want_hc = (std::strcmp(name, "hc_attn_post-42") == 0);
    const bool want_tk = (std::strcmp(name, "ffn_moe_topk-42") == 0);
    if (!want_hc && !want_tk) {
        return true;
    }
    if (ask) {
        return true; // request evaluation callback after tensor is computed
    }

    if (want_hc && t->type == GGML_TYPE_F32) {
        // Shape is [4096, 4, n_tokens]
        const int64_t ne0 = t->ne[0];
        const int64_t ne1 = t->ne[1];
        const int64_t ne2 = t->ne[2];
        const size_t slice_floats = static_cast<size_t>(ne0 * ne1);
        const size_t byte_off = static_cast<size_t>(ne2 - 1) * slice_floats * sizeof(float);
        cap->hc_attn_post_42.resize(slice_floats);
        ggml_backend_tensor_get(t, cap->hc_attn_post_42.data(), byte_off, slice_floats * sizeof(float));
        cap->got_hc = true;
    } else if (want_tk && t->type == GGML_TYPE_I32) {
        // Shape is [6, n_tokens], possibly strided view from argsort_top_k (nb[1] = 256 * 4)!
        const int64_t k = t->ne[0];
        const int64_t nt = t->ne[1];
        const size_t row_off = static_cast<size_t>(nt - 1) * t->nb[1];
        cap->moe_topk_42.resize(static_cast<size_t>(k));
        ggml_backend_tensor_get(t, cap->moe_topk_42.data(), row_off, static_cast<size_t>(k) * sizeof(int32_t));
        cap->got_topk = true;
    }
    return true;
}

static std::vector<llama_token> parse_csv(const std::string & s) {
    std::vector<llama_token> out;
    std::stringstream ss(s);
    std::string item;
    while (std::getline(ss, item, ',')) {
        if (!item.empty()) {
            out.push_back(static_cast<llama_token>(std::stoi(item)));
        }
    }
    return out;
}

int main(int argc, char ** argv) {
    if (argc < 4) {
        std::fprintf(stderr, "usage: dump_l42_state <model.gguf> <tokens_csv> <out_prefix> [threads]\n");
        return 2;
    }
    const std::string model_path = argv[1];
    const std::string arg_toks = argv[2];
    const std::string out_prefix = argv[3];
    const int32_t n_threads = (argc >= 5) ? std::stoi(argv[4]) : 16;

    llama_backend_init();
    llama_model_params mp = llama_model_default_params();
    mp.n_gpu_layers = 0;
    mp.load_mode = LLAMA_LOAD_MODE_MMAP;
    mp.use_extra_bufts = false;

    llama_model * model = llama_model_load_from_file(model_path.c_str(), mp);
    if (!model) {
        std::fprintf(stderr, "failed to load %s\n", model_path.c_str());
        return 1;
    }
    const llama_vocab * vocab = llama_model_get_vocab(model);
    const int32_t n_vocab = llama_vocab_n_tokens(vocab);

    std::vector<llama_token> toks;
    if (arg_toks.rfind("TEXT:", 0) == 0) {
        const std::string txt = arg_toks.substr(5);
        const int32_t need = -llama_tokenize(vocab, txt.c_str(), (int32_t)txt.size(), nullptr, 0, true, true);
        if (need <= 0) {
            std::fprintf(stderr, "llama_tokenize failed need=%d\n", need);
            return 1;
        }
        toks.resize((size_t)need);
        llama_tokenize(vocab, txt.c_str(), (int32_t)txt.size(), toks.data(), need, true, true);
    } else {
        toks = parse_csv(arg_toks);
    }
    if (toks.empty()) {
        std::fprintf(stderr, "empty token list\n");
        return 2;
    }

    TapCapture cap;
    cap.n_tokens = static_cast<int32_t>(toks.size());

    llama_context_params cp = llama_context_default_params();
    cp.n_ctx = static_cast<uint32_t>(std::max<int32_t>(512, cap.n_tokens + 32));
    cp.n_batch = static_cast<uint32_t>(std::max<int32_t>(512, cap.n_tokens));
    cp.n_ubatch = cp.n_batch;
    cp.n_threads = n_threads;
    cp.n_threads_batch = n_threads;
    cp.type_k = GGML_TYPE_F32;
    cp.type_v = GGML_TYPE_F32;
    cp.flash_attn_type = LLAMA_FLASH_ATTN_TYPE_DISABLED;
    cp.cb_eval = eval_tap_cb;
    cp.cb_eval_user_data = &cap;

    llama_context * ctx = llama_init_from_model(model, cp);
    if (!ctx) {
        std::fprintf(stderr, "failed to init ctx\n");
        return 1;
    }

    llama_batch_ext * batch = llama_batch_ext_init(ctx);
    llama_batch_ext_clear(batch);
    int32_t last_idx = -1;
    for (int32_t i = 0; i < cap.n_tokens; ++i) {
        const int32_t bidx = llama_batch_ext_add_token(batch, 0, toks[static_cast<size_t>(i)]);
        const llama_pos pos = i;
        llama_batch_ext_set_pos(batch, bidx, &pos);
        if (i == cap.n_tokens - 1) {
            llama_batch_ext_set_output_logits(batch, bidx, true);
            last_idx = bidx;
        }
    }

    const int32_t rc = llama_process(ctx, LLAMA_PROCESS_TYPE_DECODE, batch);
    if (rc != 0) {
        std::fprintf(stderr, "llama_process failed rc=%d\n", rc);
        return 1;
    }
    llama_synchronize(ctx);

    const float * logits = llama_get_logits_ith(ctx, last_idx);
    if (!logits || !cap.got_hc || !cap.got_topk) {
        std::fprintf(stderr, "missing capture: logits=%p hc=%d topk=%d\n",
                     (const void *)logits, (int)cap.got_hc, (int)cap.got_topk);
        return 1;
    }

    {
        std::ofstream f(out_prefix + ".hc42.f32", std::ios::binary);
        f.write(reinterpret_cast<const char *>(cap.hc_attn_post_42.data()),
                static_cast<std::streamsize>(cap.hc_attn_post_42.size() * sizeof(float)));
    }
    {
        std::ofstream f(out_prefix + ".topk42.i32", std::ios::binary);
        f.write(reinterpret_cast<const char *>(cap.moe_topk_42.data()),
                static_cast<std::streamsize>(cap.moe_topk_42.size() * sizeof(int32_t)));
    }
    {
        std::ofstream f(out_prefix + ".logits.f32", std::ios::binary);
        f.write(reinterpret_cast<const char *>(logits),
                static_cast<std::streamsize>(n_vocab * sizeof(float)));
    }

    std::printf("DUMP_OK n_tokens=%d hc_floats=%zu topk=[%d,%d,%d,%d,%d,%d]\n",
                cap.n_tokens,
                cap.hc_attn_post_42.size(),
                cap.moe_topk_42[0], cap.moe_topk_42[1], cap.moe_topk_42[2],
                cap.moe_topk_42[3], cap.moe_topk_42[4], cap.moe_topk_42[5]);

    llama_batch_ext_free(batch);
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
    return 0;
}
