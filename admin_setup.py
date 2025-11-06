#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Admin qo'shish skripti
"""

from data import load_database, add_admin, is_admin

def main():
    """Asosiy funksiya"""
    print("=== Admin Qo'shish ===\n")
    
    # Hozirgi adminlarni ko'rsatish
    data = load_database()
    print(f"Hozirgi adminlar: {data['admins']}")
    
    if not data['admins']:
        print("Hozircha adminlar yo'q")
    
    print("\nYangi admin qo'shish:")
    
    try:
        user_id = int(input("Foydalanuvchi ID ni kiriting: "))
        
        if is_admin(user_id):
            print(f"❌ {user_id} allaqachon admin!")
        else:
            if add_admin(user_id):
                print(f"✅ {user_id} admin qilib qo'shildi!")
            else:
                print(f"❌ {user_id} qo'shishda xatolik!")
                
    except ValueError:
        print("❌ Noto'g'ri ID kiritildi!")
    except KeyboardInterrupt:
        print("\n❌ Bekor qilindi")
    except Exception as e:
        print(f"❌ Xatolik: {e}")

if __name__ == "__main__":
    main()