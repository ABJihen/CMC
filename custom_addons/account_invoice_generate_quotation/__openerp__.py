# -*- coding: utf-8 -*-
{
    'name': "Supplier Invoice Generate Quotation",

    'summary': """
        Generate a quotation from a supplier invoice
        """,

    'description': """
        Generate a quotation from a supplier invoice
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','account_voucher'],

    # always loaded
    'data': [
        'security/account_invoice_generate_quotation_security.xml',
        'security/ir.model.access.csv',
        'templates.xml',
        'wizard/invoice_generate_quotation.xml',        
        'views/account_invoice_generate_quotation.xml',        
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}