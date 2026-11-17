#models.py
from django.db import models
from django.db import models
from django.contrib.auth.models import User , AbstractUser
import os
import zipfile
from django.core.files.base import ContentFile
from django.db.models.signals import post_save
from django.dispatch import receiver
from simple_history.models import HistoricalRecords
from django.utils.text import slugify
# Create your models here

class ComfortAndConvenience(models.Model):
    name = models.CharField(max_length=100,unique=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name

class TechnicalFeature(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
    

class DriverAssistanceAndSafty(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
        
        
class Exterior(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

class Car(models.Model):
    brand_name = models.CharField(max_length=100, blank=True, db_index=True)
    model = models.CharField(max_length=100, blank=True)

    main_img = models.ImageField(default='', blank=True)

    exterior_color = models.CharField(max_length=100, blank=True)
    interior_color = models.CharField(max_length=100, blank=True)

    TYPE_CHOICES = [
        ('SUV', 'SUV'),
        ('Sedan', 'Sedan'),
        ('Hatchback', 'Hatchback'),
        ('Hybrid', 'Hybrid'),
        ('Electric', 'Electric'),
        ('Coupe', 'Coupe'),
    ]

    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        blank=True,
        db_index=True
    )

    transmission = models.CharField(
        max_length=20,
        choices=[
            ('Manual', 'Manual Transmission'),
            ('Automatic', 'Automatic Transmission'),
        ],
        db_index=True
    )

    model_year = models.IntegerField(null=True, blank=True, db_index=True)
    mileage = models.IntegerField(null=True, blank=True)
    cash_price = models.IntegerField(null=True,blank=True)

    specification = models.CharField(max_length=50,null=True, blank=True)
    horsepower = models.CharField(max_length=40 , null=True, blank=True)
    engine_capacity = models.CharField(max_length=40 , null=True, blank=True)
    cylinders = models.PositiveIntegerField(null=True, blank=True)
    seating_capacity = models.PositiveIntegerField(null=True, blank=True)
    monthly_installments_price = models.CharField(max_length=40 ,null=True, blank=True)
    description = models.TextField(blank=True)

    selled = models.BooleanField(default=False, db_index=True)
    not_available = models.BooleanField(default=False, db_index=True)

    slug = models.SlugField(
        max_length=200,
        unique=True,
        db_index=True,
        blank=True,
        null=True,
    )

    technical_features = models.ManyToManyField(
        TechnicalFeature,
        blank=True,
        related_name="cars"
    )
    comfort_and_convenience = models.ManyToManyField(
        ComfortAndConvenience,
        blank=True,
        related_name="cars"
    )
    exterior = models.ManyToManyField(
        Exterior,
        blank=True,
        related_name="cars"
    )
    driver_assistance_and_safty = models.ManyToManyField(
        DriverAssistanceAndSafty,
        blank=True,
        related_name="cars"
    )

    history = HistoricalRecords()

    class Meta:
        ordering = ['-id']
        indexes = [
            models.Index(fields=['type', 'selled', 'not_available']),
            models.Index(fields=['brand_name', 'model_year']),
            models.Index(fields=['cash_price']),
        ]

    def delete_selled_car_images(self):
        """Delete all images from storage and database when a car is sold."""
        if self.selled or self.not_available:
            for img in self.images.all():  
                if img.image and os.path.exists(img.image.path):  
                    os.remove(img.image.path) 
                img.delete()  
                
    def save(self, *args, **kwargs):
        if not self.slug and self.brand_name:
            base_slug = slugify(f"{self.brand_name} {self.model}")
            slug = base_slug
            counter = 1
    
            while Car.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
    
            self.slug = slug
    
        # handle sold cars
        if self.pk:
            old_car = Car.objects.filter(pk=self.pk).first()
            if old_car and not old_car.selled and self.selled:
                self.delete_selled_car_images()
    
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand_name} {self.model}"

class CarImage(models.Model):
    car = models.ForeignKey(Car, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="car_images/" , null=True)

    def __str__(self):
        return f"{self.car.brand_name} {self.car.model}"


class CarImageZip(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE , related_name="zip_files")
    zip_file = models.FileField(upload_to="car_zips/" , null=True)

    def extract_images(self):
        """Extract all supported images from uploaded ZIP file."""

        if not self.zip_file:
            return

        try:
            with self.zip_file.open('rb') as zip_file:
                with zipfile.ZipFile(zip_file, 'r') as zip_ref:

                    for file_info in zip_ref.infolist():

                        # Skip directories
                        if file_info.is_dir():
                            continue

                        filename = file_info.filename

                        # Support uppercase and lowercase extensions
                        extension = os.path.splitext(filename)[1].lower()

                        if extension not in ['.jpg', '.jpeg', '.png', '.webp']:
                            continue

                        # Avoid nested folder paths
                        image_name = os.path.basename(
                            filename.replace('\\', '/')
                        )

                        if not image_name:
                            continue

                        image_data = zip_ref.read(file_info)

                        new_image = CarImage(car=self.car)

                        new_image.image.save(
                            image_name,
                            ContentFile(image_data),
                            save=True
                        )

            print(f"Images extracted successfully for {self.car}")

        except zipfile.BadZipFile:
            print("ERROR: Invalid or corrupted ZIP file.")

        except Exception as e:
            print(f"ERROR extracting images: {e}")
            raise

@receiver(post_save, sender=CarImageZip)
def extract_images_after_save(sender, instance, created, **kwargs):
    if created:
        instance.extract_images()



class Article(models.Model):
    user = models.ForeignKey(User,null = True, on_delete = models.SET_NULL) 
    image = models.ImageField(default='', blank=True)
    title = models.CharField(blank=True , max_length=300)
    header = models.TextField(blank=True)
    read_more = models.TextField(blank=True)

    def __str__(self):
        return self.title
    
    
class RequestsData(models.Model):
    car = models.TextField(default='', blank=True) 
    name = models.TextField(max_length=300, default='', blank=True)
    mobile_phone = models.TextField(blank=True, default='')
    Cash = 'Cash'
    Bank_Financing = 'Bank-Financing'

    PAYMENT_METHODS = [
        (Cash, 'Cash'),
        (Bank_Financing, 'Bank-Financing'),
    ]

    Arabic = 'Arabic'
    English = 'English'

    LANGUAGE = [
        (Arabic , 'Arabic'),
        (English , 'English')
    ]

    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, blank=True)
    language = models.CharField(max_length=20 , choices=LANGUAGE , blank=True)
    created_at = models.DateTimeField(auto_now_add=True , null=True)

    def __str__(self):
        return f"car:{self.car} - name:{self.name}"