# Idea: Shop

## What it is about

A small web shop. Customers order products. Every placed order is invoiced, and invoices are settled through an external payment provider.

## Who uses it

- Customers place and cancel orders.
- The accountant makes sure every placed order is invoiced and paid.

## Flow

1. A customer places an order.
2. The shop invoices the placed order.
3. The payment provider reports a payment; the accountant records it against the invoice.
4. A customer may cancel an order they no longer want.

## Result

Orders and invoices are kept apart: what the customer ordered, and what the shop bills. Delivery addresses are personal data. Payment data is regulated, and the shop never stores card data; the payment provider does. Orders must be traceable for ten years.

## Not part of the idea

- delivery and returns
- discounts and loyalty
- stock keeping
