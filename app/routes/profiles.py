from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app, send_file, abort
from flask_login import login_required, current_user
from app import db
from app.models.profile import ChildProfile
from app.utils.pdf import generate_profile_pdf
from app.utils.qr import generate_qr
import io

profiles_bp = Blueprint('profiles', __name__)


@profiles_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if not current_user.is_subscribed:
        limit = current_app.config['FREE_PROFILE_LIMIT']
        if len(current_user.profiles) >= limit:
            flash('Upgrade to add more than 1 profile.', 'warning')
            return redirect(url_for('billing.plans'))

    if request.method == 'POST':
        profile = ChildProfile(
            user_id=current_user.id,
            name=request.form.get('name', '').strip(),
            age=request.form.get('age', '').strip(),
            blood_type=request.form.get('blood_type', '').strip(),
            allergies=request.form.get('allergies', '').strip(),
            medications=request.form.get('medications', '').strip(),
            conditions=request.form.get('conditions', '').strip(),
            food_restrictions=request.form.get('food_restrictions', '').strip(),
            doctor_name=request.form.get('doctor_name', '').strip(),
            doctor_phone=request.form.get('doctor_phone', '').strip(),
            hospital=request.form.get('hospital', '').strip(),
            contact1_name=request.form.get('contact1_name', '').strip(),
            contact1_phone=request.form.get('contact1_phone', '').strip(),
            contact1_relation=request.form.get('contact1_relation', '').strip(),
            contact2_name=request.form.get('contact2_name', '').strip(),
            contact2_phone=request.form.get('contact2_phone', '').strip(),
            contact2_relation=request.form.get('contact2_relation', '').strip(),
            notes=request.form.get('notes', '').strip(),
        )
        if not profile.name:
            flash("Child's name is required.", 'danger')
            return render_template('profiles/form.html', profile=None)
        db.session.add(profile)
        db.session.commit()
        flash(f"{profile.name}'s profile created!", 'success')
        return redirect(url_for('profiles.view', profile_id=profile.id))
    return render_template('profiles/form.html', profile=None)


@profiles_bp.route('/<int:profile_id>')
@login_required
def view(profile_id):
    profile = ChildProfile.query.filter_by(id=profile_id, user_id=current_user.id).first_or_404()
    lines = [f"🚨 EMERGENCY INFO — {profile.name.upper()}",
             f"Age: {profile.age or 'N/A'}  Blood Type: {profile.blood_type or 'Unknown'}",
             f"Allergies: {profile.allergies or 'None'}",
             f"Medications: {profile.medications or 'None'}",
             f"Conditions: {profile.conditions or 'None'}",
             f"Food Restrictions: {profile.food_restrictions or 'None'}",
             f"Doctor: {profile.doctor_name or 'N/A'} — {profile.doctor_phone or 'N/A'}",
             f"Hospital: {profile.hospital or 'N/A'}",
             f"Contact 1: {profile.contact1_name or 'N/A'} — {profile.contact1_phone or 'N/A'}",
             f"Contact 2: {profile.contact2_name or 'N/A'} — {profile.contact2_phone or 'N/A'}",
             f"Notes: {profile.notes or 'None'}",
             f"Sent via SafeCard"]
    share_text = '\n'.join(lines)
    return render_template('profiles/view.html', profile=profile, share_text=share_text)


@profiles_bp.route('/<int:profile_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(profile_id):
    profile = ChildProfile.query.filter_by(id=profile_id, user_id=current_user.id).first_or_404()
    if request.method == 'POST':
        profile.name = request.form.get('name', '').strip()
        profile.age = request.form.get('age', '').strip()
        profile.blood_type = request.form.get('blood_type', '').strip()
        profile.allergies = request.form.get('allergies', '').strip()
        profile.medications = request.form.get('medications', '').strip()
        profile.conditions = request.form.get('conditions', '').strip()
        profile.food_restrictions = request.form.get('food_restrictions', '').strip()
        profile.doctor_name = request.form.get('doctor_name', '').strip()
        profile.doctor_phone = request.form.get('doctor_phone', '').strip()
        profile.hospital = request.form.get('hospital', '').strip()
        profile.contact1_name = request.form.get('contact1_name', '').strip()
        profile.contact1_phone = request.form.get('contact1_phone', '').strip()
        profile.contact1_relation = request.form.get('contact1_relation', '').strip()
        profile.contact2_name = request.form.get('contact2_name', '').strip()
        profile.contact2_phone = request.form.get('contact2_phone', '').strip()
        profile.contact2_relation = request.form.get('contact2_relation', '').strip()
        profile.notes = request.form.get('notes', '').strip()
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('profiles.view', profile_id=profile.id))
    return render_template('profiles/form.html', profile=profile)


@profiles_bp.route('/<int:profile_id>/delete', methods=['POST'])
@login_required
def delete(profile_id):
    profile = ChildProfile.query.filter_by(id=profile_id, user_id=current_user.id).first_or_404()
    db.session.delete(profile)
    db.session.commit()
    flash('Profile deleted.', 'info')
    return redirect(url_for('dashboard.index'))


@profiles_bp.route('/<int:profile_id>/pdf')
@login_required
def download_pdf(profile_id):
    profile = ChildProfile.query.filter_by(id=profile_id, user_id=current_user.id).first_or_404()
    pdf_bytes = generate_profile_pdf(profile)
    return send_file(io.BytesIO(pdf_bytes), mimetype='application/pdf',
                     as_attachment=True, download_name=f'{profile.name}-emergency-card.pdf')


@profiles_bp.route('/<int:profile_id>/qr')
@login_required
def qr_code(profile_id):
    profile = ChildProfile.query.filter_by(id=profile_id, user_id=current_user.id).first_or_404()
    share_url = url_for('profiles.shared', token=profile.share_token, _external=True)
    qr_bytes = generate_qr(share_url)
    return send_file(io.BytesIO(qr_bytes), mimetype='image/png')


@profiles_bp.route('/share/<token>')
def shared(token):
    profile = ChildProfile.query.filter_by(share_token=token).first_or_404()
    return render_template('profiles/shared.html', profile=profile)
