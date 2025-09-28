import stripe
import json
import logging
from django.conf import settings
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

logger = logging.getLogger(__name__)
stripe.api_key = settings.STRIPE_SECRET_KEY

def home(request):
    # Simple home page with a Checkout button
    return render(request, "home.html", {
        "stripe_pub": settings.STRIPE_PUBLISHABLE_KEY,
        "price_id": settings.STRIPE_PRICE_ID,
    })

def success(request):
    return render(request, "success.html")

def cancel(request):
    return render(request, "cancel.html")

def create_checkout_session(request):
    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_PRICE_ID:
        return JsonResponse({"error": "Stripe not configured. Set STRIPE_SECRET_KEY and STRIPE_PRICE_ID in env."}, status=400)
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price": settings.STRIPE_PRICE_ID,
                "quantity": 1,
            }],
            mode="subscription",
            success_url=request.build_absolute_uri('/success'),
            cancel_url=request.build_absolute_uri('/cancel'),
        )
        return JsonResponse({"id": session.id})
    except Exception as e:
        logger.exception("Stripe checkout creation failed")
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    webhook_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', None)
    event = None
    if webhook_secret:
        try:
            event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
        except Exception as e:
            logger.exception("Webhook signature verification failed.")
            return HttpResponseBadRequest()
    else:
        try:
            event = json.loads(payload)
        except Exception:
            return HttpResponseBadRequest()

    # Basic handling of a couple event types for demo
    logger.info("Received Stripe event: %s", getattr(event, 'type', event.get('type') if isinstance(event, dict) else 'unknown'))
    return JsonResponse({"status": "received"})
