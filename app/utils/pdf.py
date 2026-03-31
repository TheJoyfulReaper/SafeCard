from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
import io

PRIMARY = colors.HexColor('#2563EB')
DANGER = colors.HexColor('#EF4444')


def generate_profile_pdf(profile):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle('title', fontSize=22, textColor=PRIMARY, fontName='Helvetica-Bold', spaceAfter=4)
    story.append(Paragraph('EMERGENCY INFORMATION CARD', title_style))
    story.append(Paragraph(f'<font size=14><b>{profile.name}</b></font>', styles['Normal']))
    if profile.age:
        story.append(Paragraph(f'Age: {profile.age}   Blood Type: {profile.blood_type or "Unknown"}', styles['Normal']))
    story.append(HRFlowable(width='100%', thickness=2, color=PRIMARY, spaceAfter=8))

    def section(title, items):
        if not items:
            return
        story.append(Paragraph(f'<b>{title}</b>', ParagraphStyle('sh', fontSize=11, textColor=PRIMARY, spaceAfter=4, fontName='Helvetica-Bold')))
        for item in items:
            story.append(Paragraph(f'• {item}', styles['Normal']))
        story.append(Spacer(1, 6*mm))

    section('⚠️ ALLERGIES', profile.list_field('allergies'))
    section('💊 MEDICATIONS', profile.list_field('medications'))
    section('🏥 MEDICAL CONDITIONS', profile.list_field('conditions'))
    section('🍽️ FOOD RESTRICTIONS', profile.list_field('food_restrictions'))

    # Doctor
    if profile.doctor_name or profile.hospital:
        story.append(Paragraph('<b>👨‍⚕️ MEDICAL TEAM</b>', ParagraphStyle('sh', fontSize=11, textColor=PRIMARY, spaceAfter=4, fontName='Helvetica-Bold')))
        if profile.doctor_name:
            story.append(Paragraph(f'Doctor: {profile.doctor_name}  {profile.doctor_phone or ""}', styles['Normal']))
        if profile.hospital:
            story.append(Paragraph(f'Hospital: {profile.hospital}', styles['Normal']))
        story.append(Spacer(1, 6*mm))

    # Emergency contacts
    contacts = []
    if profile.contact1_name:
        contacts.append(f'{profile.contact1_name} ({profile.contact1_relation or "Contact"}) — {profile.contact1_phone or ""}')
    if profile.contact2_name:
        contacts.append(f'{profile.contact2_name} ({profile.contact2_relation or "Contact"}) — {profile.contact2_phone or ""}')
    section('📞 EMERGENCY CONTACTS', contacts)

    if profile.notes:
        section('📝 NOTES', [profile.notes])

    doc.build(story)
    return buffer.getvalue()
