#!/usr/bin/env python3
#
#  make_legal_test_spanish_pdf.py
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

doc = SimpleDocTemplate("../data/contrato_prueba_riesgo.pdf", pagesize=letter)
styles = getSampleStyleSheet()
story = []

title_style = ParagraphStyle(
    "TitleStyle", parent=styles["Heading1"], fontSize=18, leading=22, spaceAfter=20
)

body_style = ParagraphStyle(
    "BodyStyle", parent=styles["BodyText"], fontSize=11, leading=16, spaceAfter=12
)

story.append(Paragraph("<b>CONTRATO DE PRESTACIÓN DE SERVICIOS TECNOLÓGICOS</b>", title_style))
story.append(Spacer(1, 10))

story.append(
    Paragraph(
        """
    <b>CLÁUSULA PRIMERA: OBJETO Y DURACIÓN.</b>
    El presente acuerdo tendrá una vigencia forzosa de 24 meses a partir de la firma del mismo.
    Ninguna de las partes podrá rescindir el contrato de forma anticipada bajo ninguna
    circunstancia.
    """,
        body_style,
    )
)

story.append(
    Paragraph(
        """<b>CLÁUSULA SEGUNDA: PENALIZACIONES POR INCUMPLIMIENTO.</b>
    En caso de que el Cliente decida suspender los servicios o incurra en un retraso de pago
    superior a 5 días, se aplicará una penalización automática equivalente al 300% del valor total
    restante del contrato, pagadera de forma inmediata.""",
        body_style,
    )
)

story.append(
    Paragraph(
        """<b>CLÁUSULA TERCERA: PROPIEDAD INTELECTUAL.</b>
    Todo el código fuente, propiedad intelectual, marcas y desarrollos realizados por el Cliente
    durante la vigencia de este contrato pasarán a ser propiedad exclusiva del Proveedor,
    sin derecho a reclamación ni compensación futura.""",
        body_style,
    )
)

story.append(
    Paragraph(
        """<b>CLÁUSULA CUARTA: JURISDICCIÓN.</b>
    Para la resolución de cualquier disputa legal, las partes se someten a la jurisdicción
    exclusiva de los tribunales de las Islas Caimán, renunciando el Cliente a su derecho de litigar
    en su país de residencia.""",
        body_style,
    )
)

doc.build(story)
print("\n✅ ¡Archivo creado con éxito! Búscalo en: tests/data/contrato_prueba_riesgo.pdf")
