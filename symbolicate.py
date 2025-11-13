#!/usr/bin/env python3
import json
import subprocess
import argparse
import os
import sys

def run_atos(symbol_path, load_addr, instr_addr, arch="arm64"):
    """调用 atos 并返回符号化结果"""
    cmd = [
        "atos",
        "-o", symbol_path,
        "-arch", arch,
        "-l", hex(load_addr),
        hex(instr_addr)
    ]
    try:
        result = subprocess.check_output(cmd, stderr=subprocess.STDOUT).decode().strip()
        return result
    except subprocess.CalledProcessError as e:
        return f"[atos error] {e.output.decode().strip()}"
    except FileNotFoundError:
        return "[error] atos not found (请先安装 Xcode Command Line Tools: xcode-select --install)"

def parse_bug_file(file_path):
    """读取 bug.txt 并解析为 dict 列表"""
    with open(file_path, "r", encoding="utf-8") as f:
        raw_text = f.read().strip()
    try:
        str_list = json.loads(raw_text)
        dict_list = [json.loads(item) for item in str_list]
        return dict_list
    except Exception as e:
        print(f"❌ JSON 解析失败: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description="🧩 iOS KSCrash 符号化工具（使用 atos）"
    )
    parser.add_argument("--dsym", required=True, help="dSYM 文件路径 (.dSYM 或 DWARF 文件)")
    parser.add_argument("--bug", default="bug.txt", help="崩溃 JSON 文件路径 (默认: bug.txt)")
    parser.add_argument("--arch", default="arm64", help="架构 (默认: arm64)")
    parser.add_argument("--out", default="symbolicated.txt", help="输出文件路径")
    args = parser.parse_args()

    # 如果是 .dSYM 文件夹，自动定位到 DWARF 文件
    dsym_path = args.dsym
    if dsym_path.endswith(".dSYM"):
        dwarf_dir = os.path.join(dsym_path, "Contents", "Resources", "DWARF")
        files = os.listdir(dwarf_dir)
        if not files:
            print(f"❌ 未在 {dwarf_dir} 中找到 DWARF 文件")
            sys.exit(1)
        dsym_path = os.path.join(dwarf_dir, files[0])

    if not os.path.exists(dsym_path):
        print(f"❌ 无效的 dSYM 路径: {dsym_path}")
        sys.exit(1)

    crash_list = parse_bug_file(args.bug)
    output_lines = []

    print(f"🧠 开始符号化 (dSYM: {dsym_path})\n")

    for i, frame in enumerate(crash_list, 1):
        obj_name = frame.get("object_name", "<unknown>")
        instr_addr = frame.get("instruction_addr")
        load_addr = frame.get("object_addr")

        header = f"#{i:02d} {obj_name} 0x{instr_addr:x}" if instr_addr else f"#{i:02d} {obj_name} <no_addr>"
        print(header)
        output_lines.append(header)

        if not instr_addr or not load_addr:
            print("   ⚠️ 缺少地址字段，跳过\n")
            output_lines.append("   ⚠️ 缺少地址字段，跳过\n")
            continue

        result = run_atos(dsym_path, load_addr, instr_addr, args.arch)
        print(f"   → {result}\n")
        output_lines.append(f"   → {result}\n")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(output_lines))

    print(f"✅ 符号化完成，结果已保存到 {args.out}")

if __name__ == "__main__":
    main()
