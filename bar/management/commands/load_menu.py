from django.core.management.base import BaseCommand
from django.utils.text import slugify
from bar.models import Category, Product 

class Command(BaseCommand):
    help = 'Загружает меню бара в базу данных'

    def handle(self, *args, **kwargs):
        CATEGORIES = {
            "АВТОРСКОЕ": "signature-cocktails",
            "КЛАССИКА БАРА": "classic",
            "ВИСКИ": "whiskey",
            "КОНЬЯНК": "konyak",
            "РОМ": "rum",
            "ЛИКЕРЫ": "liquor",
            "КОКТЕЙЛИ": "highballs",
            "БЕЗАЛКОГОЛЬНЫЕ": "no-alcohol",
            "ВИНО": "wine",
            "ПИВО": "beer",
            "СИДР": "cider",
            "ЗАКУСКИ": "snacks",
            "САЛАТЫ": "salads",
            "ГОРЯЧИЕ БЛЮДА": "main-courses",
            "ДЕСЕРТЫ": "desserts",
        }

        MENU_DATA = {
            "АВТОРСКОЕ": [
                {"name": "Tambour Negroni", "desc": "London Dry gin, красный вермут, кампари, апельсиновый биттер", "price": "890.00", "size": 90},
                {"name": "Velvet Martini", "desc": "джин, сухой вермут, капля оливкового рассола, лимонная цедра", "price": "950.00", "size": 110},
                {"name": "Black Suit Old Fashioned", "desc": "бурбон, демерара-сироп, ангостура, апельсиновое масло", "price": "990.00", "size": 95},
                {"name": "Midnight Ledger", "desc": "тёмный ром, амаро, холодный кофе, ваниль, апельсин", "price": "940.00", "size": 120},
                {"name": "Smoke Letter", "desc": "мескаль, красный вермут, кампари, грейпфрут, соль", "price": "980.00", "size": 100},
                {"name": "Cedar & Honey", "desc": "джин, мёд, лимон, тимьян, настой кедра", "price": "870.00", "size": 110},
                {"name": "Nocturne Sour", "desc": "бурбон, лимон, белок, чёрная смородина, сахар", "price": "920.00", "size": 140},
                {"name": "The Green Room", "desc": "травяной ликёр, огурец, лайм, содовая, базилик", "price": "840.00", "size": 160},
                {"name": "Orchid Vice", "desc": "водка, личи, юдзу, белый виноград, лимон", "price": "890.00", "size": 130},
                {"name": "Red Hour", "desc": "джин, клубника, кампари, сухой вермут, розовый перец", "price": "910.00", "size": 120},
            ],
            "КЛАССИКА БАРА": [
                {"name": "Negroni", "desc": "джин, кампари, красный вермут", "price": "860.00", "size": 90},
                {"name": "Manhattan", "desc": "ржаной виски, красный вермут, ангостура, вишня", "price": "920.00", "size": 90},
                {"name": "Martini Dry", "desc": "джин или водка, сухой вермут, оливка или лимон", "price": "890.00", "size": 100},
                {"name": "Aperol Spritz", "desc": "апероль, игристое, содовая, апельсин", "price": "790.00", "size": 180},
                {"name": "Whiskey Sour", "desc": "бурбон, лимон, сахар, белок", "price": "850.00", "size": 130},
                {"name": "Daiquiri", "desc": "белый ром, лайм, сахар", "price": "820.00", "size": 100},
                {"name": "Margarita", "desc": "текила, трипл-сек, лайм, соль", "price": "880.00", "size": 105},
                {"name": "Espresso Martini", "desc": "водка, кофейный ликёр, эспрессо, сахар", "price": "860.00", "size": 110},
            ],
            "ВИСКИ": [
                {"name": "Jameson", "desc": "ирландский виски", "price": "690.00", "size": 50},
                {"name": "Jack Daniel’s Old No. 7", "desc": "теннессийский виски", "price": "760.00", "size": 50},
                {"name": "Monkey Shoulder", "desc": "шотландский blended malt", "price": "890.00", "size": 50},
                {"name": "Glenfiddich 12", "desc": "односолодовый шотландский виски", "price": "990.00", "size": 50},
                {"name": "Yamazaki 12", "desc": "японский односолодовый виски", "price": "1450.00", "size": 50}
            ],
            "КОНЬЯК": [
                {"name": "Hennessy VS", "desc": "коньяк", "price": "890.00", "size": 50},
                {"name": "Courvoisier VSOP", "desc": "коньяк", "price": "1290.00", "size": 50},
                {"name": "Rémy Martin VSOP", "desc": "коньяк", "price": "1490.00", "size": 50},
                {"name": "Hine Rare VSOP", "desc": "коньяк", "price": "1590.00", "size": 50},
                {"name": "Martell XO", "desc": "коньяк", "price": "2790.00", "size": 50}
            ],
            "РОМ": [
                {"name": "Bacardi Carta Blanca", "desc": "белый ром", "price": "590.00", "size": 50},
                {"name": "Havana Club 3 Años", "desc": "светлый кубинский ром", "price": "690.00", "size": 50},
                {"name": "Captain Morgan Dark", "desc": "тёмный ром", "price": "720.00", "size": 50},
                {"name": "Zacapa 23", "desc": "выдержанный гватемальский ром", "price": "1490.00", "size": 50},
                {"name": "Diplomático Reserva Exclusiva", "desc": "премиальный выдержанный ром", "price": "1590.00", "size": 50}
            ],
            "ЛИКЕРЫ": [
                {"name": "Kahlúa", "desc": "кофейный ликёр", "price": "620.00", "size": 50},
                {"name": "Baileys", "desc": "сливочный ликёр", "price": "650.00", "size": 50},
                {"name": "Cointreau", "desc": "апельсиновый ликёр", "price": "690.00", "size": 50},
                {"name": "Amaretto Disaronno", "desc": "миндальный ликёр", "price": "720.00", "size": 50},
                {"name": "Chartreuse Verte", "desc": "травяной ликёр", "price": "1490.00", "size": 50}
            ],
            "КОКТЕЙЛИ": [
                {"name": "White Collar Highball", "desc": "виски, белый вермут, содовая, лимон", "price": "780.00", "size": 180},
                {"name": "Gin Tonic House", "desc": "джин, premium tonic, лайм, огурец", "price": "760.00", "size": 200},
                {"name": "Yuzu Collins", "desc": "джин, юдзу, лимон, сахар, содовая", "price": "820.00", "size": 180},
                {"name": "Bergamot & Soda", "desc": "аперитив на бергамоте, содовая, цитрус", "price": "720.00", "size": 190},
                {"name": "Whisky Ginger Highball", "desc": "виски, ginger ale, лайм", "price": "790.00", "size": 200},
            ],
            "БЕЗАЛКОГОЛЬНЫЕ": [
                {"name": "Tea Highball", "desc": "холодный чай, цитрус, мёд, содовая", "price": "520.00", "size": 200},
                {"name": "Grape Sour 0%", "desc": "виноград, лимон, сахар, белок 0%, пенка", "price": "560.00", "size": 140},
                {"name": "Citrus Tonic", "desc": "цитрусовый кордиал, тоник, розмарин", "price": "480.00", "size": 180},
                {"name": "Noir Coffee Tonic", "desc": "колд-брю, тоник, апельсин, сахарный сироп", "price": "540.00", "size": 180},
                {"name": "Pear & Ginger Fizz", "desc": "груша, имбирь, лайм, содовая", "price": "520.00", "size": 170},
            ],
            "ВИНО": [
                {"name": "Sauvignon Blanc", "desc": "сухое белое вино", "price": "690.00", "size": 150},
                {"name": "Chardonnay", "desc": "округлое выдержанное белое", "price": "760.00", "size": 150},
                {"name": "Pinot Noir", "desc": "лёгкое красное вино", "price": "790.00", "size": 150},
                {"name": "Cabernet Sauvignon", "desc": "плотное красное вино", "price": "840.00", "size": 150},
                {"name": "Brut", "desc": "сухое игристое", "price": "790.00", "size": 125},
            ],
            "ПИВО": [
                {"name": "Lager Draft", "desc": "светлый лагер", "price": "490.00", "size": 400},
                {"name": "Pale Ale", "desc": "охмелённое светлое пиво", "price": "540.00", "size": 400},
                {"name": "Dark Ale", "desc": "тёмное пиво", "price": "560.00", "size": 400},
            ],
            "СИДР": [
                {"name": "Dry Cider", "desc": "сухой яблочный сидр", "price": "520.00", "size": 330},
                {"name": "Euro Cider", "desc": "европейский сидр", "price": "490.00", "size": 400},
            ],
            "ЗАКУСКИ": [
                {"name": "Маринованные оливки", "desc": "оливки, апельсиновая цедра, травы", "price": "390.00", "size": 120},
                {"name": "Смесь орехов", "desc": "миндаль, кешью, фундук, морская соль", "price": "420.00", "size": 100},
                {"name": "Чипсы из пармезана", "desc": "пармезан, перец, зелень", "price": "460.00", "size": 80},
                {"name": "Брускетты с томатами", "desc": "чиабатта, томаты, базилик, оливковое масло", "price": "540.00", "size": 180},
                {"name": "Сырная тарелка", "desc": "4 вида сыра, мёд, орехи, виноград", "price": "1190.00", "size": 240},
                {"name": "Мясная тарелка", "desc": "прошутто, салями, брезаола, горчица", "price": "1290.00", "size": 220},
            ],
            "САЛАТЫ": [
                {"name": "Салат с ростбифом и печёной свёклой", "desc": "ростбиф, свёкла, микс салатов, горчичная заправка, пармезан", "price": "890.00", "size": 220},
                {"name": "Цезарь с курицей", "desc": "куриное филе, романо, пармезан, сухари, соус цезарь", "price": "790.00", "size": 240},
                {"name": "Цезарь с креветками", "desc": "креветки, романо, пармезан, сухари, соус цезарь", "price": "890.00", "size": 230},
                {"name": "Буррата с томатами и рукколой", "desc": "буррата, томаты, руккола, песто, оливковое масло", "price": "950.00", "size": 250},
                {"name": "Салат с лососем и авокадо", "desc": "лосось слабой соли, авокадо, огурец, зелень, цитрусовая заправка", "price": "990.00", "size": 220}
            ],
            "ГОРЯЧИЕ БЛЮДА": [
                {"name": "Стейк бавет", "desc": "говядина, перечный соус, картофель, зелень", "price": "1990.00", "size": 280},
                {"name": "Бургер Tambour", "desc": "говяжья котлета, чеддер, лук, соус, картофель", "price": "1190.00", "size": 320},
                {"name": "Паста с грибами и трюфелем", "desc": "паста, шампиньоны, сливки, трюфельное масло", "price": "1040.00", "size": 300},
                {"name": "Курица с пюре", "desc": "куриное бедро, картофельное пюре, соус демиглас", "price": "980.00", "size": 290},
                {"name": "Лосось с овощами", "desc": "лосось, брокколи, спаржа, лимонный соус", "price": "1490.00", "size": 260},
            ],
            "ДЕСЕРТЫ": [
                {"name": "Шоколадный фондан", "desc": "шоколад, ванильное мороженое, ягоды", "price": "590.00", "size": 160},
                {"name": "Чизкейк New York", "desc": "сливочный сыр, песочная основа, ягоды", "price": "560.00", "size": 170},
                {"name": "Тирамису", "desc": "маскарпоне, кофе, савоярди, какао", "price": "540.00", "size": 180},
                {"name": "Печёная груша с мороженым", "desc": "груша, карамель, ванильное мороженое, орехи", "price": "520.00", "size": 190},
            ]
        }

        # Логика загрузки
        for cat_name, items in MENU_DATA.items():
            # 1. Создаем или получаем категорию
            slug = CATEGORIES.get(cat_name, slugify(cat_name))
            category, created = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': cat_name}
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Создана категория: {cat_name}'))

            # 2. Создаем продукты внутри этой категории
            for item in items:
                # get_or_create защищает от дублирования, если ты запустишь скрипт дважды
                product, prod_created = Product.objects.get_or_create(
                    name=item["name"],
                    category=category,
                    defaults={
                        'description': item["desc"],
                        'price': item["price"],
                        'serving_size': item["size"],
                    }
                )
                
                if prod_created:
                    self.stdout.write(self.style.SUCCESS(f'  + Добавлен: {product.name}'))
                else:
                    self.stdout.write(self.style.WARNING(f'  = Уже существует: {product.name}'))

        self.stdout.write(self.style.SUCCESS('Меню успешно загружено в базу.'))