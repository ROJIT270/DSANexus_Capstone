
import triton
import triton.language as tl

from torch._inductor.runtime import triton_helpers, triton_heuristics
from torch._inductor.runtime.triton_helpers import libdevice, math as tl_math
from torch._inductor.runtime.hints import AutotuneHint, ReductionHint, TileHint, DeviceProperties
triton_helpers.set_driver_to_gpu()

@triton_heuristics.reduction(
    size_hints={'x': 256, 'r0_': 131072},
    reduction_hint=ReductionHint.INNER,
    filename=__file__,
    triton_meta={'signature': {'in_ptr0': '*i64', 'in_ptr1': '*fp32', 'in_ptr2': '*bf16', 'out_ptr1': '*fp32', 'out_ptr2': '*fp32', 'out_ptr3': '*bf16', 'xnumel': 'i32', 'r0_numel': 'i32', 'XBLOCK': 'constexpr', 'R0_BLOCK': 'constexpr'}, 'device': DeviceProperties(type='cuda', index=0, multi_processor_count=20, cc=86, major=8, regs_per_multiprocessor=65536, max_threads_per_multi_processor=1536, max_threads_per_block=1024, warp_size=32), 'constants': {}, 'native_matmul': False, 'configs': [{(0,): [['tt.divisibility', 16]], (1,): [['tt.divisibility', 16]], (2,): [['tt.divisibility', 16]], (3,): [['tt.divisibility', 16]], (4,): [['tt.divisibility', 16]], (5,): [['tt.divisibility', 16]], (7,): [['tt.divisibility', 16]]}], 'enable_fp_fusion': True},
    inductor_meta={'grid_type': 'Grid1D', 'autotune_hints': set(), 'kernel_name': 'triton_red_fused__log_softmax__log_softmax_backward_data__to_copy_arange_div_eq_expand_nll_loss_backward_ones_like_prepare_softmax_online_scalar_tensor_sub_view_where_0', 'mutated_arg_names': [], 'optimize_mem': True, 'no_x_dim': False, 'atomic_add_found': False, 'num_load': 5, 'num_store': 3, 'num_reduction': 3, 'backend_hash': 'B0CB4BD01B88E52B00C25F6EB10C17ADEC0C58F508355AAD67FE7F6DA30E529F', 'assert_indirect_indexing': True, 'autotune_local_cache': True, 'autotune_pointwise': True, 'autotune_remote_cache': None, 'force_disable_caches': False, 'dynamic_scale_rblock': True, 'max_autotune': False, 'max_autotune_pointwise': False, 'min_split_scan_rblock': 256, 'spill_threshold': 16, 'store_cubin': False, 'deterministic': False, 'force_filter_reduction_configs': False, 'are_deterministic_algorithms_enabled': False}
)
@triton.jit
def triton_red_fused__log_softmax__log_softmax_backward_data__to_copy_arange_div_eq_expand_nll_loss_backward_ones_like_prepare_softmax_online_scalar_tensor_sub_view_where_0(in_ptr0, in_ptr1, in_ptr2, out_ptr1, out_ptr2, out_ptr3, xnumel, r0_numel, XBLOCK : tl.constexpr, R0_BLOCK : tl.constexpr):
    r0_numel = 128256
    rnumel = r0_numel
    RBLOCK: tl.constexpr = R0_BLOCK
    xoffset = tl.program_id(0) * XBLOCK
    xindex = xoffset + tl.arange(0, XBLOCK)[:, None]
    xmask = xindex < xnumel
    r0_base = tl.arange(0, R0_BLOCK)[None, :]
    rbase = r0_base
    x0 = xindex
    tmp0 = tl.load(in_ptr0 + (x0), xmask, eviction_policy='evict_last')
    tmp10 = tl.load(in_ptr1 + (0))
    tmp11 = tl.broadcast_to(tmp10, [1, 1])
    _tmp17 = tl.full([XBLOCK, R0_BLOCK], 0, tl.float32)
    _tmp22_max = tl.full([XBLOCK, R0_BLOCK], float('-inf'), tl.float32)
    _tmp22_sum = tl.zeros([XBLOCK, R0_BLOCK], tl.float32)
    for r0_offset in range(0, r0_numel, R0_BLOCK):
        r0_index = r0_offset + r0_base
        r0_mask = r0_index < r0_numel
        roffset = r0_offset
        rindex = r0_index
        r0_1 = r0_index
        tmp19 = tl.load(in_ptr2 + (r0_1 + 128256*x0), r0_mask & xmask, eviction_policy='evict_last', other=0.0).to(tl.float32)
        tmp1 = tl.full([1, 1], -100, tl.int64)
        tmp2 = tmp0 != tmp1
        tmp3 = tl.full([1, 1], 0, tl.int64)
        tmp4 = tl.where(tmp2, tmp0, tmp3)
        tmp5 = r0_1
        tmp6 = tmp4 == tmp5
        tmp7 = -1.0
        tmp8 = 0.0
        tmp9 = tl.where(tmp6, tmp7, tmp8)
        tmp12 = 1.0
        tmp13 = (tmp12 / tmp11)
        tmp14 = tl.where(tmp2, tmp13, tmp8)
        tmp15 = tmp9 * tmp14
        tmp16 = tl.broadcast_to(tmp15, [XBLOCK, R0_BLOCK])
        tmp18 = _tmp17 + tmp16
        _tmp17 = tl.where(r0_mask & xmask, tmp18, _tmp17)
        tmp20 = tmp19.to(tl.float32)
        tmp21 = tl.broadcast_to(tmp20, [XBLOCK, R0_BLOCK])

        _tmp22_max_next, _tmp22_sum_next = triton_helpers.online_softmax_combine(
            _tmp22_max, _tmp22_sum, tmp21, False
        )

        _tmp22_max = tl.where(r0_mask & xmask, _tmp22_max_next, _tmp22_max)
        _tmp22_sum = tl.where(r0_mask & xmask, _tmp22_sum_next, _tmp22_sum)
    tmp17 = tl.sum(_tmp17, 1)[:, None]

    tmp22, tmp23 = triton_helpers.online_softmax_reduce(
        _tmp22_max, _tmp22_sum, 1, False)
    tmp22 = tmp22[:, None]
    tmp23 = tmp23[:, None]
    tl.store(out_ptr1 + (x0), tmp22, xmask)
    tl.store(out_ptr2 + (x0), tmp23, xmask)
    tmp33 = tl.load(in_ptr1 + (0))
    tmp34 = tl.broadcast_to(tmp33, [1, 1])
    for r0_offset in range(0, r0_numel, R0_BLOCK):
        r0_index = r0_offset + r0_base
        r0_mask = r0_index < r0_numel
        roffset = r0_offset
        rindex = r0_index
        r0_1 = r0_index
        tmp39 = tl.load(in_ptr2 + (r0_1 + 128256*x0), r0_mask & xmask, eviction_policy='evict_first', other=0.0).to(tl.float32)
        tmp24 = tl.full([1, 1], -100, tl.int64)
        tmp25 = tmp0 != tmp24
        tmp26 = tl.full([1, 1], 0, tl.int64)
        tmp27 = tl.where(tmp25, tmp0, tmp26)
        tmp28 = r0_1
        tmp29 = tmp27 == tmp28
        tmp30 = -1.0
        tmp31 = 0.0
        tmp32 = tl.where(tmp29, tmp30, tmp31)
        tmp35 = 1.0
        tmp36 = (tmp35 / tmp34)
        tmp37 = tl.where(tmp25, tmp36, tmp31)
        tmp38 = tmp32 * tmp37
        tmp40 = tmp39.to(tl.float32)
        tmp41 = tmp40 - tmp22
        tmp42 = tl_math.log(tmp23)
        tmp43 = tmp41 - tmp42
        tmp44 = libdevice.exp(tmp43)
        tmp45 = tmp44 * tmp17
        tmp46 = tmp38 - tmp45
        tmp47 = tmp46.to(tl.float32)
        tl.store(out_ptr3 + (r0_1 + 128256*x0), tmp47, r0_mask & xmask)
