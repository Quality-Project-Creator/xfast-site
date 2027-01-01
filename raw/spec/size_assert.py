#!/usr/bin/env python3
"""体积断言（QG5）。用法见 spec/budget-assertions.md。

阈值口径：**与 T-17 `spec/quality-gates.md` §5 一致，1 MB = 1 MiB = 1 048 576 字节**，
beta.0 slim 限 8 MiB = 8,388,608 B。输出同时给十进制 MB 便于人工对照。
`--limit-mb` 为兼容旧调用保留，语义等同于 `--limit-mib`（都按 MiB 计），二者互斥。

可选 `--raw <未压缩产物>`：断言 UPX 后 ≤ 原始 80%（T-17 QG5-A3，防“忘了 UPX 也算过”）。

退出码：0 通过 / 1 超限或比例不达标 / 2 用法错误
"""
import argparse
import os
import sys

MIB = 1024 * 1024


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--limit-mib", type=float, default=None)
    ap.add_argument("--limit-mb", type=float, default=None, help="兼容别名，按 MiB 解释")
    ap.add_argument("--raw", default=None, help="UPX 前的原始产物（用于 QG5-A3 压缩比断言）")
    ap.add_argument("--label", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    limit_mib = a.limit_mib if a.limit_mib is not None else a.limit_mb
    if limit_mib is None:
        print("QG5 size gate: must pass --limit-mib (or legacy --limit-mb)", file=sys.stderr)
        return 2
    if not os.path.isfile(a.file):
        print(f"QG5 size gate: artifact not found: {a.file}", file=sys.stderr)
        return 2

    size = os.path.getsize(a.file)
    limit = int(limit_mib * MIB)
    label = a.label or os.path.basename(a.file)
    ok = size <= limit

    raw_size = None
    ratio_ok = True
    if a.raw:
        if not os.path.isfile(a.raw):
            print(f"QG5 size gate: raw artifact not found: {a.raw}", file=sys.stderr)
            return 2
        raw_size = os.path.getsize(a.raw)
        ratio_ok = size <= int(raw_size * 0.80)

    # size_band：观测带（相对限值），仅信息用途，不参与判定（CR-007 收尾项）
    if size > limit:
        band = "over"
    elif size > limit * 0.90:
        band = "critical"       # 90%–100%：超限风险最高，18:00 需记录趋势
    elif size > limit * 0.75:
        band = "watch"          # 75%–90%：留出 UPX 版本/模型增长的余量
    else:
        band = "ok"             # ≤75%：有充足余量

    if a.json:
        print(
            f'{{"artifact":"{label}","bytes":{size},"mib":{size / MIB:.2f},"mb":{size / 1_000_000:.2f},'
            f'"limit_mib":{a.limit_mib if a.limit_mb is None else a.limit_mb},'
            f'"size_band":"{band}",'
            f'"status":"{"pass" if ok and ratio_ok else "fail"}"}}'
        )
    else:
        print(f"artifact : {label}")
        print(f"bytes    : {size}")
        print(f"size     : {size / MIB:.2f} MiB ({size / 1_000_000:.2f} MB)")
        print(f"limit    : {limit_mib:g} MiB ({limit} bytes)")
        if raw_size:
            print(f"upx ratio: {size / raw_size:.2f} (raw {raw_size} B, 判据 ≤ 0.80)")

    if not ok:
        print(
            f"QG5 size gate: {label} {size / MIB:.2f} MiB ({size / 1_000_000:.2f} MB) > {limit_mib:g} MiB limit",
            file=sys.stderr,
        )
        return 1
    if not ratio_ok:
        print(
            f"QG5 size gate: {label} upx ratio {size / raw_size:.2f} > 0.80 (UPX 未生效或无效压缩)",
            file=sys.stderr,
        )
        return 1
    print("QG5 size gate: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
