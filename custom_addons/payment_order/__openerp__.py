# -*- coding: utf-8 -*-
{
    'name': "payment_order",

    'summary': """
        Print payment order""",

    'description': """
        Print payment order
    """,

    'author': "Christne Confection",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_payment','report','amount_to_text_fr', 'hr'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        #'views/layout_financial_currency.xml',
        'views/report.xml',
        'views/payment_order_view.xml',
        'views/report_paymentorder.xml',
        'views/layout.xml',
        'views/layout_file_tech.xml',
        'views/layout_sworn.xml',
        'views/layout_transfer.xml',
        'views/report_financialcurrency.xml',
        'views/report_swornstatement.xml',
        'views/report_transferorder.xml',
        'views/report_techniquefile.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}