from django.db import models

class Employee(models.Model):
    """eLibrary team member."""
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    description = models.TextField(max_length=300)
    image = models.ImageField(
        upload_to='employees/', 
        blank=True, 
        null=True, 
        help_text="Leave blank to use default profile picture"
    )
    linkedin_url = models.URLField(blank=True, null=True)
    twitter_url = models.URLField(blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Employees'
        
    def __str__(self):
        return f"{self.name} - {self.role}"
