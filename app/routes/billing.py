from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
import stripe

billing_bp = Blueprint('billing', __name__)


@billing_bp.route('/plans')
@login_required
def plans():
    return render_template('billing/plans.html',
                           stripe_public_key=current_app.config['STRIPE_PUBLIC_KEY'])


@billing_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
    plan = request.form.get('plan', 'monthly')
    price_id = current_app.config['STRIPE_PRICE_ID_ANNUAL'] if plan == 'annual' else current_app.config['STRIPE_PRICE_ID_MONTHLY']
    try:
        if not current_user.stripe_customer_id:
            customer = stripe.Customer.create(email=current_user.email, name=current_user.name)
            current_user.stripe_customer_id = customer.id
            db.session.commit()
        session = stripe.checkout.Session.create(
            customer=current_user.stripe_customer_id,
            payment_method_types=['card'],
            line_items=[{'price': price_id, 'quantity': 1}],
            mode='subscription',
            success_url=url_for('billing.success', _external=True),
            cancel_url=url_for('billing.plans', _external=True),
        )
        return redirect(session.url, code=303)
    except Exception:
        flash('Payment error. Please try again.', 'danger')
        return redirect(url_for('billing.plans'))


@billing_bp.route('/success')
@login_required
def success():
    flash('Subscription activated! You can now add unlimited profiles.', 'success')
    return redirect(url_for('dashboard.index'))


@billing_bp.route('/webhook', methods=['POST'])
def webhook():
    stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
    payload = request.get_data(as_text=True)
    sig_header = request.headers.get('Stripe-Signature')
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, current_app.config['STRIPE_WEBHOOK_SECRET'])
    except Exception:
        return '', 400

    if event['type'] in ('customer.subscription.updated', 'customer.subscription.created'):
        sub = event['data']['object']
        from app.models.user import User
        user = User.query.filter_by(stripe_customer_id=sub['customer']).first()
        if user:
            user.stripe_subscription_id = sub['id']
            user.subscription_status = sub['status']
            db.session.commit()
    elif event['type'] == 'customer.subscription.deleted':
        sub = event['data']['object']
        from app.models.user import User
        user = User.query.filter_by(stripe_customer_id=sub['customer']).first()
        if user:
            user.subscription_status = 'inactive'
            db.session.commit()
    return '', 200
