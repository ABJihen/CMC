# -*- coding: utf-8 -*-
{
    'name': "insurance_cmc",

    'summary': """
        Ajout état récap facture pour l'assurence """,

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
    'depends': ['base','report_xls','account','partner_cmc','account_invoice_currency'],

    # always loaded
    'data': [
        'security/insurance_cmc_security.xml',
        #'security/ir.model.access.csv',  
        'templates.xml',
        'views/insurance_cmc_view.xml',
        'wizard/insurance_cmc_view.xml',      
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}