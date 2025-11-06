import logging
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, 
    InlineKeyboardButton, ReplyKeyboardMarkup, 
    KeyboardButton, FSInputFile
)

from data import (
    load_database, save_user, get_user, is_admin, add_admin,
    get_cart, add_to_cart, remove_from_cart, clear_cart, get_cart_total,
    create_order, get_user_orders, get_all_orders, update_order_status,
    get_text, get_menu, get_categories, get_category_products, get_product
)

logger = logging.getLogger(__name__)

# Router yaratish
router = Router()

# FSM holatlari
class UserStates(StatesGroup):
    phone = State()
    address = State()

# Asosiy handlerlar
@router.message(Command('start'))
async def cmd_start(message: Message, state: FSMContext):
    """Botni ishga tushirish"""
    await state.clear()
    
    user_id = message.from_user.id
    user = get_user(user_id)
    
    if user and user.get('phone') and user.get('address'):
        # Foydalanuvchi ro'yxatdan o'tgan
        if is_admin(user_id):
            await show_admin_menu(message)
        else:
            await show_main_menu(message)
    else:
        # Foydalanuvchi ro'yxatdan o'tmagan
        await message.answer(
            get_text("start"),
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]],
                resize_keyboard=True
            )
        )
        await state.set_state(UserStates.phone)

@router.message(StateFilter(UserStates.phone))
async def process_phone(message: Message, state: FSMContext):
    """Telefon raqamini qabul qilish"""
    if message.contact:
        phone = message.contact.phone_number
        await state.update_data(phone=phone)
        
        await message.answer(
            get_text("address_request"),
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text="📍 Manzilni yuborish", request_location=True)]],
                resize_keyboard=True
            )
        )
        await state.set_state(UserStates.address)
    else:
        await message.answer("❌ Iltimos, telefon raqamingizni yuboring!")

@router.message(StateFilter(UserStates.address))
async def process_address(message: Message, state: FSMContext):
    """Manzilni qabul qilish"""
    user_data = await state.get_data()
    phone = user_data.get('phone')
    
    if message.location:
        address = f"{message.location.latitude}, {message.location.longitude}"
    elif message.text and len(message.text) > 10:
        address = message.text
    else:
        await message.answer("❌ Iltimos, to'liq manzil kiriting!")
        return
    
    # Foydalanuvchini saqlash
    save_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
        phone=phone,
        address=address
    )
    
    await message.answer(
        get_text("registration_success"),
        reply_markup=ReplyKeyboardMarkup(keyboard=[], resize_keyboard=True)
    )
    await state.clear()
    
    # Asosiy menyuni ko'rsatish
    if is_admin(message.from_user.id):
        await show_admin_menu(message)
    else:
        await show_main_menu(message)

# Asosiy menyu
async def show_main_menu(message: Message):
    """Asosiy menyuni ko'rsatish"""
    menu = get_menu("main")
    keyboard = []
    
    for key, text in menu.items():
        keyboard.append([KeyboardButton(text=text)])
    
    await message.answer(
        get_text("main_menu"),
        reply_markup=ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    )

# Foydalanuvchi menyu handlerlari
@router.message(F.text == "🍽 Do'kon")
async def cmd_shop(message: Message):
    """Do'kon menyusi"""
    categories = get_categories()
    keyboard = []
    
    for key, category in categories.items():
        keyboard.append([KeyboardButton(text=category["name"])])
    
    keyboard.append([KeyboardButton(text="⬅️ Orqaga")])
    
    await message.answer(
        get_text("choose_category"),
        reply_markup=ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    )

@router.message(F.text == "🛒 Savat")
async def cmd_cart(message: Message):
    """Savat menyusi"""
    cart = get_cart(message.from_user.id)
    
    if not cart:
        await message.answer(get_text("cart_empty"))
        return
    
    cart_text = "🛒 Savatingiz:\n\n"
    total = 0
    
    for item in cart.values():
        item_total = item["price"] * item["quantity"]
        total += item_total
        cart_text += f"🍔 {item['name']}\n"
        cart_text += f"💰 {item['price']} so'm x {item['quantity']} = {item_total} so'm\n\n"
    
    cart_text += f"💰 Jami: {total} so'm"
    
    keyboard = [
        [KeyboardButton(text="💳 Buyurtma berish")],
        [KeyboardButton(text="🗑 Savatni tozalash")],
        [KeyboardButton(text="⬅️ Orqaga")]
    ]
    
    await message.answer(
        cart_text,
        reply_markup=ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    )

@router.message(F.text == "📖 Mening buyurtmalarim")
async def cmd_orders(message: Message):
    """Buyurtmalar menyusi"""
    orders = get_user_orders(message.from_user.id)
    
    if not orders:
        await message.answer("📋 Sizda hali buyurtmalar yo'q")
        return
    
    orders_text = "📋 Sizning buyurtmalaringiz:\n\n"
    
    for order in orders[-5:]:  # Oxirgi 5 ta buyurtma
        orders_text += f"🆔 Buyurtma #{order['id']}\n"
        orders_text += f"💰 Jami: {order['total']} so'm\n"
        orders_text += f"📊 Holat: {order['status']}\n"
        orders_text += f"📅 Sana: {order['created_at'][:10]}\n\n"
    
    await message.answer(orders_text)

@router.message(F.text == "📞 Biz bilan bog'lanish")
async def cmd_contact(message: Message):
    """Aloqa ma'lumotlari"""
    await message.answer(get_text("contact_info"))

@router.message(F.text == "ℹ️ Biz haqimizda")
async def cmd_about(message: Message):
    """Biz haqimizda"""
    await message.answer(get_text("about_info"))

@router.message(F.text == "⚙️ Sozlamalar")
async def cmd_settings(message: Message):
    """Sozlamalar"""
    await message.answer("⚙️ Sozlamalar bo'limi hozircha ishlamayapti")

# Kategoriya mahsulotlari
@router.message(F.text.in_(["🍔 Burgerlar", "🥤 Ichimliklar", "🍟 Qo'shimcha taomlar", "🍰 Shirinliklar"]))
async def show_category_products(message: Message):
    """Kategoriya mahsulotlarini ko'rsatish"""
    categories = get_categories()
    category_name = message.text
    
    # Kategoriya kalitini topish
    category_key = None
    for key, category in categories.items():
        if category["name"] == category_name:
            category_key = key
            break
    
    if not category_key:
        await message.answer("❌ Kategoriya topilmadi")
        return
    
    products = get_category_products(category_key)
    category = categories[category_key]
    
    # Mahsulotlar matnini tayyorlash
    products_text = f"{category_name}\n\n"
    keyboard_buttons = []
    
    for i, (key, product) in enumerate(products.items(), 1):
        products_text += f"{i}. {product['name']}\n"
        products_text += f"   {product['description']}\n"
        products_text += f"   💰 {product['price']} so'm\n\n"
        
        keyboard_buttons.append(
            InlineKeyboardButton(
                text=str(i),
                callback_data=f"add_to_cart:{category_key}:{key}"
            )
        )
    
    # Inline keyboard yaratish
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    keyboard.inline_keyboard.append(keyboard_buttons)
    keyboard.inline_keyboard.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")])
    
    # Rasm yuborish
    try:
        photo = FSInputFile(category["image"])
        await message.answer_photo(
            photo=photo,
            caption=products_text,
            reply_markup=keyboard
        )
    except:
        await message.answer(
            products_text,
            reply_markup=keyboard
        )

# Savat handlerlari
@router.message(F.text == "💳 Buyurtma berish")
async def cmd_checkout(message: Message):
    """Buyurtma berish"""
    cart = get_cart(message.from_user.id)
    
    if not cart:
        await message.answer(get_text("cart_empty"))
        return
    
    order = create_order(message.from_user.id)
    
    if order:
        order_text = f"✅ {get_text('order_placed')}\n\n"
        order_text += f"🆔 Buyurtma raqami: #{order['id']}\n"
        order_text += f"💰 Jami: {order['total']} so'm\n"
        order_text += f"📊 Holat: {order['status']}\n\n"
        order_text += "Tez orada siz bilan bog'lanamiz!"
        
        await message.answer(order_text)
        await show_main_menu(message)
    else:
        await message.answer("❌ Buyurtma yaratishda xatolik!")

@router.message(F.text == "🗑 Savatni tozalash")
async def cmd_clear_cart(message: Message):
    """Savatni tozalash"""
    clear_cart(message.from_user.id)
    await message.answer("✅ Savat tozalandi")
    await show_main_menu(message)

@router.message(F.text == "⬅️ Orqaga")
async def cmd_back(message: Message):
    """Orqaga qaytish"""
    await show_main_menu(message)

# Callback handlerlari
@router.callback_query(F.data.startswith("add_to_cart:"))
async def callback_add_to_cart(callback: CallbackQuery):
    """Mahsulotni savatga qo'shish"""
    try:
        _, category, product_key = callback.data.split(":")
        
        if add_to_cart(callback.from_user.id, category, product_key):
            product = get_product(category, product_key)
            await callback.answer(f"✅ {product['name']} savatga qo'shildi!")
        else:
            await callback.answer("❌ Xatolik yuz berdi!")
    except Exception as e:
        logger.error(f"Callback xatolik: {e}")
        await callback.answer("❌ Xatolik yuz berdi!")

@router.callback_query(F.data == "cancel")
async def callback_cancel(callback: CallbackQuery):
    """Bekor qilish"""
    await callback.message.delete()
    await callback.answer("❌ Bekor qilindi")

# Admin funksiyalari
async def show_admin_menu(message: Message):
    """Admin menyusini ko'rsatish"""
    menu = get_menu("admin")
    keyboard = []
    
    for key, text in menu.items():
        keyboard.append([KeyboardButton(text=text)])
    
    await message.answer(
        get_text("admin_welcome"),
        reply_markup=ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    )

@router.message(F.text == "📋 Buyurtmalar")
async def cmd_admin_orders(message: Message):
    """Admin buyurtmalar"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Siz admin emassiz!")
        return
    
    orders = get_all_orders()
    
    if not orders:
        await message.answer("📋 Hozircha buyurtmalar yo'q")
        return
    
    orders_text = "📋 Barcha buyurtmalar:\n\n"
    
    for order in orders[-10:]:  # Oxirgi 10 ta buyurtma
        orders_text += f"🆔 Buyurtma #{order['id']}\n"
        orders_text += f"👤 Foydalanuvchi ID: {order['user_id']}\n"
        orders_text += f"💰 Jami: {order['total']} so'm\n"
        orders_text += f"📊 Holat: {order['status']}\n"
        orders_text += f"📅 Sana: {order['created_at'][:10]}\n\n"
    
    await message.answer(orders_text)

@router.message(F.text == "👥 Foydalanuvchilar")
async def cmd_admin_users(message: Message):
    """Admin foydalanuvchilar"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Siz admin emassiz!")
        return
    
    data = load_database()
    users = data["users"]
    
    if not users:
        await message.answer("👥 Foydalanuvchilar yo'q")
        return
    
    users_text = f"👥 Jami foydalanuvchilar: {len(users)}\n\n"
    
    for user in users[-10:]:  # Oxirgi 10 ta foydalanuvchi
        users_text += f"👤 {user.get('full_name', 'Noma\'lum')}\n"
        users_text += f"📱 {user.get('phone', 'Noma\'lum')}\n"
        users_text += f"🆔 ID: {user['id']}\n\n"
    
    await message.answer(users_text)

@router.message(F.text == "📊 Statistika")
async def cmd_admin_statistics(message: Message):
    """Admin statistika"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Siz admin emassiz!")
        return
    
    data = load_database()
    
    stats_text = "📊 Statistika:\n\n"
    stats_text += f"👥 Foydalanuvchilar: {len(data['users'])}\n"
    stats_text += f"📋 Buyurtmalar: {len(data['orders'])}\n"
    stats_text += f"🛒 Faol savatlar: {len([c for c in data['carts'].values() if c])}\n"
    
    # Buyurtmalar jami summasini hisoblash
    total_revenue = sum(order['total'] for order in data['orders'])
    stats_text += f"💰 Jami daromad: {total_revenue} so'm\n"
    
    await message.answer(stats_text)

@router.message(F.text == "🍔 Mahsulotlar")
async def cmd_admin_products(message: Message):
    """Admin mahsulotlar"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Siz admin emassiz!")
        return
    
    categories = get_categories()
    products_text = "🍔 Mahsulotlar:\n\n"
    
    for category_key, category in categories.items():
        products_text += f"{category['name']}:\n"
        for product_key, product in category['products'].items():
            products_text += f"  • {product['name']} - {product['price']} so'm\n"
        products_text += "\n"
    
    await message.answer(products_text)

# Handlerlarni ro'yxatdan o'tkazish
def register_handlers(dp):
    """Barcha handlerlarni ro'yxatdan o'tkazish"""
    dp.include_router(router)
