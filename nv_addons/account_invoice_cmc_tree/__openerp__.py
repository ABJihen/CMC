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

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','account_invoice_cmc'],

    # always loaded
    'data': [
        
        'views/account_invoice_cmc_view.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}