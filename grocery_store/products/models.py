from django.db import models


class Product(models.Model):

    name = models.CharField(max_length=100)

    price = models.FloatField()

    quantity = models.IntegerField()

    def __str__(self):
        return self.name

class Customer(models.Model):

    name = models.CharField(max_length=100)

    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name
class Bill(models.Model):
    customer = models.ForeignKey(
    Customer,
    on_delete=models.CASCADE,
    null=True
)
    created_at = models.DateTimeField(auto_now_add=True)

    total_amount = models.FloatField(default=0)

    def __str__(self):
        return f"Bill {self.id}"


class BillItem(models.Model):

    bill = models.ForeignKey(
        Bill,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.IntegerField()

    price = models.FloatField()

    subtotal = models.FloatField()

    def __str__(self):
        return self.product.name