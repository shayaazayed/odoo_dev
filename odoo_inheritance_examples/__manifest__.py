# -*- coding: utf-8 -*-
{
    'name': 'Odoo Inheritance Examples',
    'version': '1.0.0',
    'category': 'Technical',
    'summary': 'أمثلة شاملة على الوراثة في Odoo',
    'description': """
        هذا المودول يحتوي على أمثلة عملية لجميع أنواع الوراثة في Odoo:
        1. Python Inheritance - إنشاء Classes وتجاوز الدوال
        2. Model Inheritance - Traditional و Delegation
        3. View Inheritance - تعديل الواجهات
    """,
    'author': 'Odoo Developer',
    'website': 'https://www.odoo.com',
    'depends': ['base', 'sale', 'sale_management'],
    'data': [
        'views/sale_order_views.xml',
        'views/property_views.xml',
        'security/ir.model.access.csv',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}