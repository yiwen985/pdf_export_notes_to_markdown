# 安装: pip install pdfannots
# 命令: pdfannots --no-group -f md -o notes.md 文档.pdf

import sys
from pathlib import Path
import shutil
import fitz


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


# --------------------------------
# 1. 构建 页 -> 章节 映射（内部使用）
# --------------------------------
def build_page_chapter_map(doc):
    toc = doc.get_toc()
    page_map = {}
    current_chapter = "未分类"

    if not toc:
        for p in range(1, doc.page_count + 1):
            page_map[p] = current_chapter
        return page_map

    toc = sorted(toc, key=lambda x: x[2])
    idx = 0

    for page in range(1, doc.page_count + 1):
        while idx < len(toc) and toc[idx][2] <= page:
            current_chapter = toc[idx][1]
            idx += 1
        page_map[page] = current_chapter

    return page_map


# --------------------------------
# 2. 提取高亮文字
# --------------------------------
def extract_highlight_text(page, annot):
    text = ""
    if not annot.vertices:
        return text

    for i in range(0, len(annot.vertices), 4):
        quad = fitz.Quad(annot.vertices[i : i + 4])
        rect = quad.rect
        text += page.get_text("text", clip=rect)

    return text.strip()


def add_sharp_before_chapter(chapter: str, base_level: int = 1) -> str:
    level = base_level + chapter.split()[0].count(".")
    return f"{'#' * level} 📘 {chapter}"


# --------------------------------
# 3. 主流程：导出 Markdown
# --------------------------------
def pymupdf_extract_annots(pdf: Path, md1: Path, base_level: int = 1):
    doc = fitz.open(pdf)
    page_chapter_map = build_page_chapter_map(doc)

    with open(md1, "w", encoding="utf-8") as md:
        # md.write("# PDF 高亮与注释（按章节）\n\n")

        last_chapter = None

        for page_idx in range(doc.page_count):
            page = doc[page_idx]
            annots = page.annots()
            if not annots:
                continue

            chapter = page_chapter_map[page_idx + 1]

            # 章节变化时写标题
            if chapter != last_chapter:
                # md.write(f"## 📘 {chapter}\n\n")
                md.write(f"{add_sharp_before_chapter(chapter, base_level)}\n\n")
                last_chapter = chapter

            for annot in annots:
                annot_type = annot.type[1]
                comment = annot.info.get("content", "").strip()

                # 高亮 / 下划线 / 删除线
                if annot_type in ("Highlight", "Underline", "StrikeOut"):
                    text = extract_highlight_text(page, annot)
                    if not text:
                        continue

                    md.write(f"> {text}\n\n")

                    if comment:
                        md.write(f"💬 **注释**：\n{comment}\n\n")

                # 纯文本注释
                elif annot_type == "Text":
                    if comment:
                        md.write(f"💬 **注释**：\n{comment}\n\n")

    doc.close()


def export_pdf_notes_to_markdown(file_path: Path, base_level: int = 1):
    """_summary_

    Args:
        file_path (Path): _description_
        base_level (int, optional): 章节前添加几个 # . Defaults to 1.

    Raises:
        Exception: 非 pdf 文件
        Exception: 文件不存在
    """
    if not file_path.suffix.lower().endswith(".pdf"):
        raise Exception(f"非 pdf 文件：{file_path}")
    if not file_path.exists():
        raise Exception(f"文件不存在：{file_path}")

    pdf: Path = Path(file_path)
    md: Path = pdf.with_suffix(".md")
    if md.exists():
        is_replace: bool = input(f"{md} 已存在，是否替换(y/n)：") == "y"
        if not is_replace:
            md = get_unique_path(md)

    pymupdf_extract_annots(pdf, md, base_level)


def main():
    files: list[str] = []
    stop: bool = False

    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        stop = True
        print("没有文件。请拖动文件到该脚本上")

    base_level = 1
    try:
        base_level = int(input("章节基于几个 # (默认为1)："))
        base_level = base_level if base_level >= 0 else 1
    except Exception:
        pass

    for file in files:
        try:
            export_pdf_notes_to_markdown(Path(file), base_level)
        except Exception as e:
            stop = True
            print(e)

    if stop:
        input()


if __name__ == "__main__":
    main()
