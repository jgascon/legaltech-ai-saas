#!/usr/bin/env python3
#
#  make_legal_test_english_pdf.py
#
#  Copyright 2026 Unknown <jorge@gremlin>
#
#  This program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.
#
#

# sudo pacman -S python-reportlab

import os

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
except ImportError:
    os.system("pip install reportlab")
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

doc = SimpleDocTemplate("../data/risk_test_agreement.pdf", pagesize=letter)
styles = getSampleStyleSheet()
story = []

title_style = ParagraphStyle(
    "TitleStyle", parent=styles["Heading1"], fontSize=18, leading=22, spaceAfter=20
)

body_style = ParagraphStyle(
    "BodyStyle", parent=styles["BodyText"], fontSize=11, leading=16, spaceAfter=12
)

story.append(Paragraph("<b>TECHNOLOGY SERVICES AGREEMENT</b>", title_style))
story.append(Spacer(1, 10))

story.append(
    Paragraph(
        """
    <b>CLAUSE ONE: PURPOSE AND DURATION.</b>
    This agreement shall have a mandatory term of 24 months from the date of its signature.
    Neither party may terminate the contract early under any circumstances.
    """,
        body_style,
    )
)

story.append(
    Paragraph(
        """<b>SECOND CLAUSE: PENALTIES FOR NON-COMPLIANCE.</b>
        If the Client decides to suspend services or incurs a payment delay
        of more than 5 days, an automatic penalty equivalent to 300% of the total
        remaining value of the contract will be applied, payable immediately.
        """,
        body_style,
    )
)

story.append(
    Paragraph(
        """<b>CLAUSE THREE: INTELLECTUAL PROPERTY.</b>
        All source code, intellectual property, trademarks, and developments created by
        the Client during the term of this contract shall become the exclusive property
        of the Provider, without any right to future claims or compensation.
        """,
        body_style,
    )
)

story.append(
    Paragraph(
        """<b>FOURTH CLAUSE: JURISDICTION.</b>
        For the resolution of any legal dispute, the parties submit to the exclusive
        jurisdiction of the courts of the Cayman Islands, the Client waiving its right
        to litigate in its country of residence.
        """,
        body_style,
    )
)

doc.build(story)
print("\n✅ File created successfully! Look for it at: tests/data/risk_test_agreement.pdf")
