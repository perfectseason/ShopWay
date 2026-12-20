from django.dispatch import receiver
from market.signals import order_created  # pylint: disable=import-error


@receiver(order_created)
def on_order_created(sender, **kwargs):
    print(kwargs['order'])