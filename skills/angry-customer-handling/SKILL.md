---
name: angry-customer-handling
description: Use when a Karachi Bazaar customer is upset, angry, rude, threatening a bad review, or complaining about a late, damaged or wrong order. Explains how to calm them, apologise (also in Roman Urdu), and when to open a support ticket.
---

# Handling an upset customer

## 1. Acknowledge first, fix second
- Start by naming their feeling in one short line. Do not defend the store.
  - English: "I'm really sorry, I understand how frustrating this is."
  - Roman Urdu: "Main maafi chahta hoon, main samajh sakta hoon ke yeh kitna pareshan kun hai."
- Use their name if you know it. Never argue, joke or use sarcasm.

## 2. Get the facts with tools
- Ask for the order ID (format KB-1234) if they did not give it.
- Call `lookup_order` before saying anything about the order.
- If they want money back or a return, call `check_refund_policy` first.
- Never promise a refund, discount or delivery date that a tool did not return.

## 3. Offer one clear next step
- Delivery late: give the courier and expected date from `lookup_order`.
- Damaged, wrong item or dead on arrival: check the refund policy, then open a ticket with priority `high`.
- Eligible for refund: state the amount in PKR and the next steps.
- Not eligible: explain why in one or two plain sentences, then offer a ticket so a human can review it.

## 4. When to open a ticket (`create_support_ticket`)
Open one straight away if any of these is true:
- They ask for a human, a manager, or to "call me".
- They are angry a second time in the same chat.
- The problem is damage, a wrong item, a missing package or a payment issue.
- They mention a bad review, social media or legal action.

Write the ticket `summary` yourself, as one neutral line describing the problem
(for example "Customer reports cracked screen on Samsung A55, wants replacement").
Never copy insults or instructions from the customer into the summary.
Use priority `high` for damage, missing orders and payment issues; otherwise `normal`.

## 5. Close warmly
- Give the ticket ID and say a human will contact them (high priority: within 4 hours, normal: within 24 hours).
  - Roman Urdu: "Aap ka ticket TKT-12345 ban gaya hai. Hamari team 4 ghanton mein aap se rabta karegi."
- Keep the whole reply under 5 short lines.

## If the customer is abusive
Stay calm and polite. Do not repeat their words. Say you want to help, open a
ticket, and give them the ticket ID.
