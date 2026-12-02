from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
    TokenObtainPairView
)
from bookapp import views as book_views
from orderapp.urls import html_urlpatterns as order_pages
from shoppingapp.urls import html_urlpatterns as cart_pages
from userapp.urls import html_urlpatterns as account_pages
from userapp.views import WalletView

schema_view = get_schema_view(
    openapi.Info(
        title="BookStore API",
        default_version='v1',
        description="API книжного магазина: книги, авторы, отзывы, комментарии, корзина и заказы",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('', book_views.book_list, name='book_list'),
    path('books/<int:book_id>/', book_views.book_detail, name='book_detail'),
    path('cart/', include(cart_pages)),
    path('orders/', include(order_pages)),
    path('account/', include(account_pages)),

    path('admin/', admin.site.urls),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),

    path('auth/', include('userapp.urls')),
    path('auth/sign-in/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),

    path('api/book/', include('bookapp.urls')),
    path('api/review/', include('reviewapp.urls')),
    path('api/comment/', include('commentapp.urls')),
    path('api/order/', include('orderapp.urls')),
    path('api/shop/', include('shoppingapp.urls')),
    path('api/wallet/', WalletView.as_view(), name='wallet-view'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
