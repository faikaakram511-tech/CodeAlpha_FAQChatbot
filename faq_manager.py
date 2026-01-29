"""
FAQ Manager Module
Handles CRUD operations for FAQ database

Author: CodeAlpha Internship Project
"""

import json
import os
from datetime import datetime


class FAQManager:

    def __init__(self, faq_file="faqs.json"):
        self.faq_file = faq_file
        self.faqs = []
        self._load_faqs()

    def _load_faqs(self):
        if os.path.exists(self.faq_file):
            try:
                with open(self.faq_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.faqs = data.get("faqs", [])
            except Exception:
                self._create_default_faqs()
        else:
            self._create_default_faqs()

    def _save_faqs(self):
        try:
            with open(self.faq_file, "w", encoding="utf-8") as f:
                json.dump({"faqs": self.faqs}, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False

    def _create_default_faqs(self):
        now = datetime.now().isoformat()

        data = [
            ("How do I reset my password?", "Click 'Forgot Password' on the login page and follow instructions.", "Account Management", ["password","reset","login"]),
            ("What are your business hours?", "We operate Monday to Friday, 9 AM to 6 PM.", "General", ["hours","support"]),
            ("How do I track my order?", "Go to Order History in your account to track shipments.", "Orders", ["track","order"]),
            ("What payment methods do you accept?", "We accept Visa, MasterCard, PayPal, and bank transfers.", "Billing", ["payment","card"]),
            ("How can I contact customer support?", "Email support@example.com or use live chat.", "Support", ["contact","support"]),
            ("What is the capital of Pakistan?", "The capital of Pakistan is Islamabad.", "General Knowledge", ["capital","pakistan","Islamabad"]),
            ("Where is my order?", "Go to Order History to check the status.", "Orders", ["order","status"]),
            ("Can I cancel my order?", "Orders can be canceled within 24 hours.", "Orders", ["cancel","order"]),
            ("Do you offer refunds?", "Refunds are processed within 5-7 business days.", "Billing", ["refund","billing"]),
            ("How do I change my email?", "Go to Account Settings to update your email.", "Account Management", ["email","change"]),
            ("How do I delete my account?", "Settings → Account → Delete Account.", "Account Management", ["account","delete"]),
            ("Do you ship internationally?", "Yes, we ship to most countries.", "Shipping", ["ship","international"]),
            ("How do I apply a discount code?", "Enter code during checkout.", "Billing", ["discount","promo"]),
            ("Do you offer same-day delivery?", "Available in selected cities.", "Shipping", ["delivery","same-day"]),
            ("Which courier do you use?", "We use DHL, FedEx, and local partners.", "Shipping", ["courier","shipping"]),
            ("How long does shipping take?", "3-10 days depending on location.", "Shipping", ["shipping","delivery"]),
            ("Where can I download invoice?", "Invoices are in Order Details.", "Billing", ["invoice","billing"]),
            ("Do you have a mobile app?", "Yes, it is available on iOS and Android.", "General", ["app","mobile"]),
            ("Is my data secure?", "We use encryption to protect customer data.", "Security", ["data","security"]),
            ("Can I pay cash on delivery?", "Cash on Delivery is available in selected areas.", "Billing", ["cash","delivery"]),
            ("How to register?", "Click Signup and fill the form.", "General", ["register","signup"]),
            ("How to login?", "Enter email and password to login.", "General", ["login","access"]),
            ("Why is my payment failing?", "Check card validity or try another payment.", "Billing", ["payment","fail"]),
            ("Do you provide 24/7 support?", "Yes, support is available 24/7.", "Support", ["support","24/7"]),
            ("Can I return my items?", "Items can be returned within 14 days.", "Orders", ["return","refund"]),
            ("What is AI?", "AI refers to Artificial Intelligence.", "Education", ["ai","artificial"]),
            ("What is Machine Learning?", "Machine Learning trains systems using data.", "Education", ["machine","learning"]),
            ("What is Deep Learning?", "Deep Learning uses neural networks.", "Education", ["deep","neural"]),
            ("What is Python?", "Python is a popular programming language.", "Programming", ["python","programming"]),
            ("What is JavaScript?", "JavaScript is used for web development.", "Programming", ["javascript","web"]),
            ("What is Cloud Computing?", "Cloud means remote servers for data and computing.", "Technology", ["cloud","computing"]),
            ("Do you offer internships?", "Internship openings are posted on our careers page.", "General", ["internship","career"]),
            ("Can I update my shipping address?", "Yes, before order shipment.", "Orders", ["shipping","address"]),
            ("Can I change payment method?", "Payment method cannot be changed after placing order.", "Billing", ["payment","change"]),
            ("Do you offer EMI?", "EMI is available on selected cards.", "Billing", ["emi","installment"]),
            ("Where are you located?", "We are located globally with online support.", "General", ["location","address"]),
            ("How long does refund take?", "Refund takes up to 7 business days.", "Billing", ["refund","days"]),
            ("What currencies do you support?", "We support USD, EUR, GBP, PKR, and more.", "Billing", ["currency","payment"]),
            ("What countries do you ship to?", "We ship to more than 120 countries.", "Shipping", ["ship","countries"]),
            ("How do I update my phone number?", "Account Settings → Phone → Update", "Account Management", ["phone","update"]),
            ("Do you store my credit card details?", "We do not store sensitive card details.", "Security", ["card","secure"])
        ]

        self.faqs = [
            {
                "id": i + 1,
                "question": q,
                "answer": a,
                "category": c,
                "keywords": k,
                "created_at": now
            }
            for i, (q, a, c, k) in enumerate(data)
        ]

        self._save_faqs()

    def get_all_faqs(self):
        return [faq for faq in self.faqs if "question" in faq and "answer" in faq]

    def add_faq(self, question, answer, category="General"):
        new_id = max([faq["id"] for faq in self.faqs], default=0) + 1
        faq = {
            "id": new_id,
            "question": question.strip(),
            "answer": answer.strip(),
            "category": category.strip(),
            "keywords": question.lower().split()[:5],
            "created_at": datetime.now().isoformat()
        }
        self.faqs.append(faq)
        return self._save_faqs()

    def delete_faq(self, faq_id):
        original_len = len(self.faqs)
        self.faqs = [faq for faq in self.faqs if faq["id"] != faq_id]
        return len(self.faqs) < original_len and self._save_faqs()
