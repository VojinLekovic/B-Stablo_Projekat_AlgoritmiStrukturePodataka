import csv


class BTN:
    def __init__(self, leaf=True) :
        self.leaf = leaf
        self.keys = []
        self.values = []
        self.children = []


class BT :
    def __init__(self, degree=2) :
        self.root = BTN()
        self.degree = degree

    def search(self, key, node=None) :
        if node is None:
            node = self.root

        i = 0
        while i < len(node.keys) and key > node.keys[i] :
            i += 1

        if i < len(node.keys) and key == node.keys[i] :
            return node.values[i]

        if node.leaf :
            return None

        return self.search(key, node.children[i])

    def insert(self, key, value) :
        existing = self.search(key)

        if existing is not None :
            existing.append(value)
            return

        root = self.root

        if len(root.keys) == (2 * self.degree) - 1 :
            new_root = BTN(leaf=False)
            new_root.children.append(root)
            self.split_child(new_root, 0)
            self.root = new_root
            self.insert_non_full(new_root, key, [value])
        else:
            self.insert_non_full(root, key, [value])

    def insert_non_full(self, node, key, value) :
        i = len(node.keys) - 1

        if node.leaf:
            node.keys.append("")
            node.values.append([])

            while i >= 0 and key < node.keys[i] :
                node.keys[i + 1] = node.keys[i]
                node.values[i + 1] = node.values[i]
                i -= 1

            node.keys[i + 1] = key
            node.values[i + 1] = value

        else :
            while i >= 0 and key < node.keys[i] :
                i -= 1

            i += 1

            if len(node.children[i].keys) == (2 * self.degree) - 1 :
                self.split_child(node, i)

                if key > node.keys[i]:
                    i += 1

            self.insert_non_full(node.children[i], key, value)

    def split_child(self, parent, index):
        degree = self.degree
        child = parent.children[index]
        new_child = BTN(leaf=child.leaf)

        middle_key = child.keys[degree - 1]
        middle_value = child.values[degree - 1]

        new_child.keys = child.keys[degree:]
        new_child.values = child.values[degree:]

        child.keys = child.keys[:degree - 1]
        child.values = child.values[:degree - 1]

        if not child.leaf:
            new_child.children = child.children[degree:]
            child.children = child.children[:degree]

        parent.keys.insert(index, middle_key)
        parent.values.insert(index, middle_value)
        parent.children.insert(index + 1, new_child)

    def display(self, node=None, level=0):
        if node is None:
            node = self.root

        print("Nivo", level, ":", node.keys)

        if not node.leaf:
            for child in node.children:
                self.display(child, level + 1)


class ProductIndexDatabase :
    def __init__(self):
        self.products = {}
        self.name_index = BT(degree=2)

    def load_products(self, file_name):
        with open(file_name, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for product in reader:
                product_id = product["document_id"]
                product_name = product["name"]

                if product_id and product_name:
                    self.products[product_id] = product

                    index_key = product_name.lower().strip()
                    self.name_index.insert(index_key, product_id)

    def find_by_name(self, name):
        key = name.lower().strip()
        product_ids = self.name_index.search(key)

        if product_ids is None:
            return []

        results = []

        for product_id in product_ids:
            product = self.products[product_id]
            results.append(product)

        return results

    def print_product(self, product) :
        print("\n--- Proizvod pronađen ---")
        print("Naziv:", product.get("name"))
        print("Kategorija:", product.get("category"))
        print("Cijena:", product.get("price"), "€")
        print("Količina:", product.get("quantity"))
        print("Prodavnica:", product.get("shopName"))
        print("Lokacija:", product.get("location"))
        print("Kontakt:", product.get("contact"))
        print("Opis:", product.get("description"))
        print("ID proizvoda:", product.get("document_id"))

    def print_results(self, results):
        if not results:
            print("\nProizvod nije pronađen u B-stablo indeksu.")
            return

        for product in results:
            self.print_product(product)


database = ProductIndexDatabase()
database.load_products("products.csv")

print("B-stablo indeks je uspješno kreiran.")
print("Broj učitanih proizvoda:", len(database.products))

print("\nStruktura B-stabla:")
database.name_index.display()

print("\nPretraga proizvoda po nazivu:")

search_name = input("Unesi naziv proizvoda: ")
results = database.find_by_name(search_name)
database.print_results(results)