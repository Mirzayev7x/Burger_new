import json
import os
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

DATABASE_FILE = 'burger_shop.json'

def load_database() -> Dict[str, Any]:
    """Ma'lumotlar bazasini yuklash"""
    try:
        if not os.path.exists(DATABASE_FILE):
            return create_initial_database()
        
        with open(DATABASE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Ma'lumotlar bazasini yuklashda xatolik: {e}")
        return create_initial_database()

def save_database(data: Dict[str, Any]) -> bool:
    """Ma'lumotlar bazasini saqlash"""
    try:
        with open(DATABASE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"Ma'lumotlar bazasini saqlashda xatolik: {e}")
        return False

def create_initial_database() -> Dict[str, Any]:
    """Boshlang'ich ma'lumotlar bazasini yaratish"""
    initial_data = {
        "users": [],
        "admins": [6843547253],
        "orders": [],
        "carts": {},
        "next_order_id": 1,
        "settings": {
            "bot_name": "Burger House",
            "currency": "so'm",
            "language": "uz"
        },
        "texts": {
            "start": "🍔 Burger House botiga xush kelibsiz!\n\nBizning bot orqali eng mazali burgerlarni buyurtma qiling!",
            "phone_request": "📱 Telefon raqamingizni yuboring:",
            "address_request": "📍 Manzilingizni kiriting:",
            "registration_success": "✅ Ro'yxatga muvaffaqiyatli qo'shildingiz!",
            "main_menu": "🏠 Asosiy menyu",
            "choose_category": "🍽 Kategoriyani tanlang:",
            "cart_empty": "🛒 Savatingiz bo'sh",
            "order_placed": "✅ Buyurtma qabul qilindi!",
            "admin_welcome": "👨‍💼 Admin panelga xush kelibsiz!",
            "contact_info": "📞 Biz bilan bog'lanish:\n\n📱 Telefon: +998 90 123 45 67\n📧 Email: info@burgerhouse.uz\n📍 Manzil: Toshkent sh., Amir Temur ko'chasi 1-uy",
            "about_info": "🏪 Burger House haqida:\n\nBiz 2020 yildan beri eng mazali burgerlarni tayyorlaymiz. Bizning maqsadimiz - har bir mijozga sifatli va mazali taom yetkazish."
        },
        "menu": {
            "main": {
                "shop": "🍽 Do'kon",
                "cart": "🛒 Savat",
                "orders": "📖 Mening buyurtmalarim",
                "contact": "📞 Biz bilan bog'lanish",
                "about": "ℹ️ Biz haqimizda",
                "settings": "⚙️ Sozlamalar"
            },
            "admin": {
                "orders": "📋 Buyurtmalar",
                "users": "👥 Foydalanuvchilar",
                "statistics": "📊 Statistika",
                "products": "🍔 Mahsulotlar",
                "back": "⬅️ Orqaga"
            },
            "cart": {
                "checkout": "💳 Buyurtma berish",
                "clear": "🗑 Savatni tozalash",
                "back": "⬅️ Orqaga"
            }
        },
        "categories": {
            "burgers": {
                "name": "🍔 Burgerlar",
                "image": "img/burgers.png",
                "products": {
                "classic_burger": {
                    "name": "Klassik Burger",
                        "description": "Go'sht, pishloq, pomidor, salat",
                        "price": 25000,
                        "id": 1
                },
                "cheese_burger": {
                    "name": "Chizburger",
                        "description": "Go'sht, ikki qatlam pishloq, sous",
                        "price": 28000,
                        "id": 2
                },
                "big_burger": {
                    "name": "Big Burger",
                        "description": "Katta burger, ikki qatlam go'sht",
                        "price": 35000,
                        "id": 3
                },
                "chicken_burger": {
                    "name": "Tovuq Burger",
                        "description": "Tovuq filesi, salat, sous",
                        "price": 30000,
                        "id": 4
                    }
                }
            },
            "drinks": {
                "name": "🥤 Ichimliklar",
                "image": "img/drinks.png",
                "products": {
                "cola": {
                    "name": "Coca Cola",
                        "description": "0.5L sovuq ichimlik",
                        "price": 8000,
                        "id": 5
                },
                "fanta": {
                    "name": "Fanta",
                        "description": "0.5L apelsinli ichimlik",
                        "price": 8000,
                        "id": 6
                },
                "water": {
                    "name": "Suv",
                        "description": "0.5L toza suv",
                        "price": 3000,
                        "id": 7
                },
                "coffee": {
                    "name": "Qahva",
                        "description": "0.5L Issiq qahva",
                        "price": 12000,
                        "id": 8
                    }
                }
            },
            "sides": {
                "name": "🍟 Qo'shimcha taomlar",
                "image": "img/sides.png",
                "products": {
                "fries": {
                    "name": "Kartoshka fri",
                        "description": "Xirrangan kartoshka",
                        "price": 15000,
                        "id": 9
                },
                "onion_rings": {
                    "name": "Piyoz halqalari",
                        "description": "Qovurilgan piyoz halqalari",
                        "price": 18000,
                        "id": 10
                },
                "nuggets": {
                    "name": "Nagetlar",
                        "description": "Tovuq nagetlari (6 dona)",
                        "price": 22000,
                        "id": 11
                },
                "wings": {
                    "name": "Tovuq qanoti",
                        "description": "Achchiq tovuq qanoti (4 dona)",
                        "price": 25000,
                        "id": 12
                    }
                }
            },
            "desserts": {
                "name": "🍰 Shirinliklar",
                "image": "img/desserts.png",
                "products": {
                "ice_cream": {
                    "name": "Muzqaymoq",
                        "description": "Vanilli muzqaymoq",
                        "price": 30000,
                        "id": 13
                },
                "cake": {
                    "name": "Tort",
                        "description": "Shokoladli tort bo'lagi",
                        "price": 30000,
                        "id": 14
                },
                "donut": {
                    "name": "Donut",
                        "description": "Glazurli donut",
                        "price": 30000,
                        "id": 15
                },
                "milkshake": {
                    "name": "Molkosheyk",
                        "description": "Vanilli molkosheyk",
                        "price": 30000,
                        "id": 16
                    }
                }
            }
        }
    }
    
    save_database(initial_data)
    return initial_data

def init_database():
    """Ma'lumotlar bazasini ishga tushirish"""
    load_database()
    logger.info("Ma'lumotlar bazasi ishga tushirildi")

# Foydalanuvchi funksiyalari
def save_user(user_id: int, username: str, full_name: str, phone: str = None, address: str = None) -> bool:
    """Foydalanuvchini saqlash"""
    data = load_database()
    
    user = {
        "id": user_id,
        "username": username,
        "full_name": full_name,
        "phone": phone,
        "address": address,
        "registered_at": datetime.now().isoformat(),
        "last_seen": datetime.now().isoformat()
    }
    
    # Foydalanuvchi mavjudligini tekshirish
    existing_user = next((u for u in data["users"] if u["id"] == user_id), None)
    if existing_user:
        # Mavjud foydalanuvchini yangilash
        existing_user.update(user)
    else:
        # Yangi foydalanuvchi qo'shish
        data["users"].append(user)
    
    return save_database(data)

def get_user(user_id: int) -> Optional[Dict[str, Any]]:
    """Foydalanuvchini olish"""
    data = load_database()
    return next((u for u in data["users"] if u["id"] == user_id), None)

def is_admin(user_id: int) -> bool:
    """Admin ekanligini tekshirish"""
    data = load_database()
    return user_id in data["admins"]

def add_admin(user_id: int) -> bool:
    """Admin qo'shish"""
    data = load_database()
    if user_id not in data["admins"]:
        data["admins"].append(user_id)
        return save_database(data)
    return False

# Savat funksiyalari
def get_cart(user_id: int) -> Dict[str, Any]:
    """Foydalanuvchi savatini olish"""
    data = load_database()
    return data["carts"].get(str(user_id), {})

def add_to_cart(user_id: int, category: str, product_key: str, quantity: int = 1) -> bool:
    """Mahsulotni savatga qo'shish"""
    data = load_database()
    cart_key = str(user_id)
    
    if cart_key not in data["carts"]:
        data["carts"][cart_key] = {}
    
    item_key = f"{category}:{product_key}"
    
    if item_key in data["carts"][cart_key]:
        data["carts"][cart_key][item_key]["quantity"] += quantity
    else:
        product = data["categories"][category]["products"][product_key]
        data["carts"][cart_key][item_key] = {
            "category": category,
            "product_key": product_key,
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity
        }
    
    return save_database(data)

def remove_from_cart(user_id: int, category: str, product_key: str) -> bool:
    """Mahsulotni savatdan olib tashlash"""
    data = load_database()
    cart_key = str(user_id)
    
    if cart_key in data["carts"]:
        item_key = f"{category}:{product_key}"
        if item_key in data["carts"][cart_key]:
            del data["carts"][cart_key][item_key]
            return save_database(data)
    return False

def clear_cart(user_id: int) -> bool:
    """Savatni tozalash"""
    data = load_database()
    cart_key = str(user_id)
    
    if cart_key in data["carts"]:
        data["carts"][cart_key] = {}
        return save_database(data)
    return False

def get_cart_total(user_id: int) -> int:
    """Savat jami summasini hisoblash"""
    cart = get_cart(user_id)
    total = 0
    for item in cart.values():
        total += item["price"] * item["quantity"]
    return total

# Buyurtma funksiyalari
def create_order(user_id: int) -> Optional[Dict[str, Any]]:
    """Yangi buyurtma yaratish"""
    data = load_database()
    cart = get_cart(user_id)
    
    if not cart:
        return None
    
    order = {
        "id": data["next_order_id"],
        "user_id": user_id,
        "items": cart.copy(),
        "total": get_cart_total(user_id),
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    
    data["orders"].append(order)
    data["next_order_id"] += 1
    
    if save_database(data):
        clear_cart(user_id)
        return order
    return None

def get_user_orders(user_id: int) -> List[Dict[str, Any]]:
    """Foydalanuvchi buyurtmalarini olish"""
    data = load_database()
    return [order for order in data["orders"] if order["user_id"] == user_id]

def get_all_orders() -> List[Dict[str, Any]]:
    """Barcha buyurtmalarni olish"""
    data = load_database()
    return data["orders"]

def update_order_status(order_id: int, status: str) -> bool:
    """Buyurtma holatini yangilash"""
    data = load_database()
    
    for order in data["orders"]:
        if order["id"] == order_id:
            order["status"] = status
            return save_database(data)
    return False

# Ma'lumotlar olish funksiyalari
def get_text(key: str) -> str:
    """Matn olish"""
    data = load_database()
    return data["texts"].get(key, key)

def get_menu(menu_type: str) -> Dict[str, str]:
    """Menyu olish"""
    data = load_database()
    return data["menu"].get(menu_type, {})

def get_categories() -> Dict[str, Dict[str, Any]]:
    """Kategoriyalarni olish"""
    data = load_database()
    return data["categories"]

def get_category_products(category: str) -> Dict[str, Dict[str, Any]]:
    """Kategoriya mahsulotlarini olish"""
    data = load_database()
    return data["categories"].get(category, {}).get("products", {})

def get_product(category: str, product_key: str) -> Optional[Dict[str, Any]]:
    """Mahsulot ma'lumotini olish"""
    data = load_database()
    return data["categories"].get(category, {}).get("products", {}).get(product_key)