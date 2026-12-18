# -*- coding: utf-8 -*-
{
    'name': "bank_cash",

    'summary': """
                adaptation module caisse
                """,

    'description': """
        adaptation module caisse
    """,

    'author': "Christine Confection",
    'website': "http://www.ChristineConfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','account_cancel','amount_to_text_fr','customer_portfolio_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'security/bank_cash_security.xml',
        'views/bank_cash_view.xml',
        'templates.xml',
        'report/report_cash_voucher.xml',
        'report/report.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}