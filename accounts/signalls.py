from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

@receiver(post_save, sender='accounts.Users')
def create_profile(sender, instance, created, **kwargs):
    if created:
        from .models import Profile 
        Profile.objects.create(user=instance)