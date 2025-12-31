# 安装: pip install pdfannots
# 命令: pdfannots --no-group -f md -o notes.md 文档.pdf

import subprocess
import sys
from pathlib import Path
import shutil


def is_cmd_installed(cmd: str):
    return True if shutil.which(cmd) else False


def get_unique_path(path):
    """
    如果文件已存在，则在文件名后添加 (n)
    例如: test.md -> test (1).md -> test (2).md
    """
    path = Path(path)
    if not path.exists():
        return path

    name = path.stem  # 文件名（不含后缀）
    suffix = path.suffix  # 后缀（如 .md）
    parent = path.parent  # 父目录

    counter = 1
    while True:
        # 生成新的候选路径
        new_path = parent / f"{name} ({counter}){suffix}"
        if not new_path.exists():
            return new_path
        counter += 1


def export_pdf_notes_to_markdown(file_path: str):
    """pdfannots --no-group -f md -o notes.md 文档.pdf

    Args:
        file_path (str): _description_

    Raises:
        Exception: pdfannots 未安装
        Exception: 非 pdf 文件
    """
    if not is_cmd_installed("pdfannots"):
        raise Exception("pdfannots 未安装。请用 pip install pdfannots 安装")
    if not file_path.lower().endswith(".pdf"):
        raise Exception(f"非 pdf 文件：{file_path}")

    pdf: Path = Path(file_path)
    md: Path = pdf.with_suffix(".md")
    if md.exists():
        is_replace: bool = input(f"{md} 已存在，是否替换(y/n)：") == "y"
        if not is_replace:
            md = get_unique_path(md)
    command = ["pdfannots", "--no-group", "-f", "md", "-o", md, pdf]
    subprocess.run(command)


def main():
    files: list[str] = []
    stop: bool = False

    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        stop = True
        print("没有文件。请拖动文件到该脚本上")

    for file in files:
        try:
            export_pdf_notes_to_markdown(file)
        except Exception as e:
            stop = True
            print(e)

    if stop:
        input()


if __name__ == "__main__":
    main()
