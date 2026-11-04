class book:
    def __init__(self, title, author, publisher, price, author_royalty):
        self._title = title
        self._author = author
        self._publisher = publisher
        self._price = price
        self._author_royalty = author_royalty

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, title):
        self._title = title

    @property
    def author(self):
        return self._author

    @author.setter
    def author(self, author):
        self._author = author

    @property
    def publisher(self):
        return self._publisher

    @publisher.setter
    def publisher(self, publisher):
        self._publisher = publisher

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, price):
        self._price = price

    @property
    def author_royalty(self):
        return self._author_royalty

    @author_royalty.setter
    def author_royalty(self, author_royalty):
        self._author_royalty = author_royalty

    def royalty(self, copies_sold):
        if copies_sold <= 500:
            royalty_amount = copies_sold * self.price * 0.10

        elif copies_sold <= 1500:
            first_500 = 500 * self.price * 0.10
            remaining_copies = copies_sold - 500
            royalty_amount = first_500 + remaining_copies * self.price * 0.125

        else:
            first_500 = 500 * self.price * 0.10
            next_1000 = 1000 * self.price * 0.125
            remaining_copies = copies_sold - 1500
            royalty_amount = (
                first_500 + next_1000 + remaining_copies * self.price * 0.15
                )

        self.author_royalty = royalty_amount
        return royalty_amount

class ebook(book):
    def __init__(self, title, author, publisher, price, author_royalty, ebook_format):
        super().__init__(
            title,
            author,
            publisher,
            price,
            author_royalty
        )
        self._ebook_format = ebook_format

    @property
    def ebook_format(self):
        return self._ebook_format

    @ebook_format.setter
    def ebook_format(self, ebook_format):
        self._ebook_format = ebook_format

    def royalty(self, copies_sold):
        book_royalty = super().royalty(copies_sold)
        gst = book_royalty * 0.12
        final_royalty = book_royalty - gst

        self.author_royalty = final_royalty
        return final_royalty