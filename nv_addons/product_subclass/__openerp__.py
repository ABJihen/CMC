# -*- coding: utf-8 -*-
{
    'name': "CA PAR CATEGORIE ET SOUS CLASSE",


    'description': """
        CA PAR CATEGORIE ET SOUS CLASSE ..
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','product_cmc','accounting_reporting','product_cmc_search'],

    # always loaded
    'data': [
        #'data/data.xml',
        #'templates.xml',
        'views/product_cmc_view.xml',
        #'product_cmc_sequence.xml',
        #'security/product_cmc_security.xml',
        #'views/product_data.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}