from django.contrib import admin
from django.core.exceptions import PermissionDenied
from .models import Case,Insight,Lead
admin.site.site_header='LeadsLab AI · Edición'
@admin.register(Case,Insight)
class Editor(admin.ModelAdmin):
    list_display=('title','language','status','published','updated')
    list_filter=('language','status')
    search_fields=('title','body')
    prepopulated_fields={'slug':('title',)}
    def has_change_permission(self,request,obj=None):
        return super().has_change_permission(request,obj) and (not obj or obj.status!='live' or request.user.is_superuser)
    def save_model(self,request,obj,form,change):
        if obj.status=='live' and not request.user.is_superuser:raise PermissionDenied
        super().save_model(request,obj,form,change)
    def get_form(self,request,obj=None,**kwargs):
        form=super().get_form(request,obj,**kwargs)
        if not request.user.is_superuser and 'status' in form.base_fields:
            form.base_fields['status'].choices=[('draft','Borrador'),('review','En revisión')]
        return form
@admin.register(Lead)
class Inbox(admin.ModelAdmin):
    list_display=('name','topic','created','handled')
    list_filter=('topic','handled')
    readonly_fields=('name','email','topic','message','consent','created')
    def has_add_permission(self,request):return False
from .models import EditorialPhoto
admin.site.register(EditorialPhoto)
