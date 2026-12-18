# -*- coding: utf-8 -*-
{
    'name': "PAYMENT TITRE REPORTING",

    'summary': """
        PAYMENT TITRE REPORTING""",

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','customer_portfolio_update','transit_titre_attach','account_invoice_currency','account_invoice_cmc'],

    # always loaded
    'data': [
        'views/account_voucher_view.xml',
        'wizard/report_voucher_wiz.xml',
        'views/voucher_reporting_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        
    ],
}