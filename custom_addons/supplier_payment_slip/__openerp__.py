# -*- coding: utf-8 -*-
{
    'name': "Supplier payment slip",

    'summary': """
        Supplier payment slip
        """,

    'description': """
        Print supplier payment slip
    """,

    'author': "CCI Services",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_voucher','account_payment','bank_check'],

    # always loaded
    'data': [
        'report.xml',
        'report/supplier_payment_slip_report_templates.xml',
    ],
}