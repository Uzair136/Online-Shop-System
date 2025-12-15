import streamlit as st


PRODUCTS_INVENTORY = {
    "t-shirt": {"price": 19.99, "quantity": 350},
    "jeans": {"price": 49.50, "quantity": 180},
    "sneakers": {"price": 85.00, "quantity": 120},
    "coffee_mug": {"price": 12.00, "quantity": 500},
    "notebook": {"price": 5.99, "quantity": 750},
}


if ( 'cart' not in st.session_state ):
    st.session_state['cart'] = {}


def get_product_stock(product_name):
    return PRODUCTS_INVENTORY.get(product_name, {}).get('quantity', 0)


def add_to_cart(product_name, quantity_to_add):
    if ( quantity_to_add > 0 ):
        current_stock = get_product_stock(product_name)
        if ( quantity_to_add > current_stock ):
            st.toast(f"Only {current_stock} left for {product_name.title()}")
            return

        if ( product_name in st.session_state['cart'] ):
            st.session_state.cart[product_name]['quantity'] += quantity_to_add
        else:
            st.session_state.cart[product_name] = {
                'price': PRODUCTS_INVENTORY[product_name]['price'],
                'quantity': quantity_to_add,
            }

        PRODUCTS_INVENTORY[product_name]['quantity'] -= quantity_to_add
        st.toast(f"{product_name.title()} added")
    else:
        st.toast("Invalid quantity")


def remove_item_from_cart(product_name):
    if ( product_name in st.session_state.cart ):
        removed_quantity = st.session_state.cart[product_name]['quantity']
        if ( product_name in PRODUCTS_INVENTORY ):
            PRODUCTS_INVENTORY[product_name]['quantity'] += removed_quantity
        del st.session_state.cart[product_name]
        st.toast(f"{product_name.title()} removed")


def update_cart_quantity(product_name):
    new_quantity = st.session_state[f"cart_qty_{product_name}"]
    old_quantity = st.session_state.cart.get(product_name, {}).get('quantity', 0)
    diff = new_quantity - old_quantity

    if ( new_quantity <= 0 ):
        remove_item_from_cart(product_name)
        return

    if ( diff > 0 ):
        current_stock = get_product_stock(product_name)
        if ( diff > current_stock ):
            st.session_state[f"cart_qty_{product_name}"] = old_quantity
            st.toast("Stock limit reached")
            return

    if ( product_name in PRODUCTS_INVENTORY ):
        PRODUCTS_INVENTORY[product_name]['quantity'] -= diff

    st.session_state.cart[product_name]['quantity'] = new_quantity


def calculate_total():
    total = 0.0
    for item in st.session_state.cart.values():

        total += item['quantity'] * item['price']
    return total


st.set_page_config(page_title="Shop", layout="centered")
st.title("Mini Store")


menu = st.sidebar.radio("Menu", ["Browse", "Cart", "Checkout"])


def show_products():
    st.subheader("Available Products")
    for ( product_name , details ) in PRODUCTS_INVENTORY.items():
        box = st.container(border=True)
        with box:
            st.markdown(f"### {product_name.title()}")
            st.write(f"Price : ${details['price']:.2f}")
            st.write(f"Stock : {details['quantity']}")

            if ( details['quantity'] > 0 ):
                qty = st.number_input(
                    "Quantity",
                    min_value=1,
                    max_value=details['quantity'],
                    value=1,
                    key=f"in_{product_name}"
                )
                st.button(
                    "Add",
                    on_click=add_to_cart,
                    args=(product_name , qty),
                    key=f"add_{product_name}"
                )
            else:
                st.warning("Out of stock")


def view_cart():
    st.subheader("Your Cart")
    if ( not st.session_state.cart ):
        st.info("Cart empty")
    else:
        for ( product_name , item ) in list(st.session_state.cart.items()):
            row = st.container(border=True)
            with row:
                st.write(product_name.title())
                st.write(f"${item['price']:.2f}")
                max_qty = get_product_stock(product_name) + item['quantity']
                st.number_input(
                    "Qty",
                    min_value=1,
                    max_value=max_qty,
                    value=item['quantity'],
                    key=f"cart_qty_{product_name}",
                    on_change=update_cart_quantity,
                    args=(product_name ,)
                )
                st.write(f"Subtotal : ${item['price'] * item['quantity']:.2f}")
                st.button(
                    "Remove",
                    on_click=remove_item_from_cart,
                    args=(product_name ,),
                    key=f"rm_{product_name}"
                )

        st.markdown("---")
        st.metric("Total", f"${calculate_total():.2f}")


def check_out():
    st.subheader("Checkout")
    if ( not st.session_state.cart ):
        st.warning("Nothing to checkout")
        return

    for ( name , item ) in st.session_state.cart.items():
        st.write(f"{item['quantity']} x {name.title()}")

    st.markdown("---")
    st.metric("Amount Due", f"${calculate_total():.2f}")

    if ( st.button("Pay Now") ):
        st.success("Order placed")
        st.session_state.cart = {}


if ( menu == "Browse" ):
    show_products()

elif ( menu == "Cart" ):
    view_cart()

elif ( menu == "Checkout" ):
    check_out()
