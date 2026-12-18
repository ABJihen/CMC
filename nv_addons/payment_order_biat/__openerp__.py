# -*- coding: utf-8 -*-
{
    'name': "Payment Order BIAT",

    'summary': """
        Print Payment Order BIAT""",

    'description': """
        Print Payment Order BIAT
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_payment','report','payment_order','declaration_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        #'views/layout_financial_currency.xml',
        #'views/account_invoice_view.xml',
        #'views/report.xml',
        'views/payment_order_view.xml',
        #'views/layout_transfer.xml',
        #'views/report_transferorder.xml',
        #'views/report_transferorderbte.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        
    ],
}