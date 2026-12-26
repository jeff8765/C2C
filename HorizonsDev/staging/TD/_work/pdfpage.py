# -*- coding: utf-8 -*-
"""Render pages of a PDF to PNG files (for reading scanned sources):  python pdfpage.py <pdf> <out prefix> <first> <last> [zoom]
Also prints the text layer of those pages if there is one."""
import sys

import fitz


def main():
    pdf, prefix, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1.6
    doc = fitz.open(pdf)
    print('pages', doc.page_count)
    for i in range(first - 1, min(last, doc.page_count)):
        page = doc[i]
        t = page.get_text().strip()
        if t:
            sys.stdout.write(('--- page %d text ---\n%s\n' % (i + 1, t)).encode('ascii', 'replace').decode())
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
        out = '%s_p%d.png' % (prefix, i + 1)
        pix.save(out)
        print(out, pix.width, pix.height)


if __name__ == '__main__':
    main()
