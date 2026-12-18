# -*- coding: utf-8 -*-
{
    'name': "Tax Number Validation (TN)",

    'summary': """
        Validation for Tunisian Partner's tax numbers.
        """,

    'description': """
        Tax number format: 7 digits + 3 uppercase letters + 3 digits 
    """,

    'author': "CCI Services",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'partner_cmc'],
}