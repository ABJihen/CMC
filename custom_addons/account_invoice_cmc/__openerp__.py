# -*- coding: utf-8 -*-
{
    'name': "account_invoice_cmc",

    'summary': """
        Adapt invoice To cmc process
        """,

    'description': """
        ajout des champs dans la facture client
        avoir et facture meme sequence

    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','partner_cmc','stock_account','stock','account_cancel','sale_stock', 'report_xls','account_voucher','stock_cmc'],

    # always loaded
    'data': [
        'data/sequence_data.xml',
        'security/ir.model.access.csv',
        'security/account_invoice_cmc_security.xml',
        'templates.xml',
        'wizard/wizard.xml',
        'report/account_invoice_list_xls.xml',
        'views/account_invoice_cmc_view.xml',
        'views/account_voucher_state_view.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}