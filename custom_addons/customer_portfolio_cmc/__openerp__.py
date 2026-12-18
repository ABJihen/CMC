# -*- coding: utf-8 -*-
{
    'name': "customer_portfolio_cmc",

    'summary': """Customer Portfolio CMC""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_voucher','account_payment','bank_check', 'report_xls'],

    # always loaded
    'data': [
        'security/customer_portfolio_security.xml',
        'security/ir.model.access.csv',
        'templates.xml',
        'report.xml',
        'views/report_paymentslip.xml',
        'views/report_account_voucher.xml',
        'views/customer_portfolio_cmc.xml',
        'views/customer_portfolio_sequence.xml',
        'views/report_receipt.xml',
        'views/report_customer_payment_allocations.xml',
        'report.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}