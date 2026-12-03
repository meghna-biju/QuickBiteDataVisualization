def avg_order_value(orders):
    totals = {}
    counts = {} #counts is used to keep track of the number of orders for each customer
    for order in orders:
        cust = order["customer"]
        amt= order["amount"]
        if cust not in totals: #initialising totals to 0 to avoid Key Error
            totals[cust] = 0
            counts[cust] = 0
        if amt is not None: #when amt is None, cannot be added to int type
            totals[cust] = totals[cust] + amt
            counts[cust] = counts[cust] + 1
    result = {}
    for cust in totals:
        if counts[cust]>0: #to avoid division by 0
            result[cust] = totals[cust] / counts[cust] #changed len(orders) to counts[cust] to get the number of orders by customer and not total orders
        else:
            result[cust] = None #to print if total amt of a customer order is None
    return result

if __name__== "__main__":
    sample=[
        {"customer": "A", "amount": 100},
        {"customer": "A", "amount": 50},
        {"customer": "B", "amount": None},]
    print(avg_order_value(sample))