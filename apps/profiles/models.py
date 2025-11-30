from django.db import models


class PrivacyPolicy(models.Model):
    content = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to='privacy_policy/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Privacy Policy (updated {self.updated_at})"


class TermsAndConditions(models.Model):
    content = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to='terms_and_conditions/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Terms & Conditions (updated {self.updated_at})"

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"FAQ: {self.question}"
