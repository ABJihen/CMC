# -*- coding: utf-8 -*-
{
    'name': "RECHERCHE ARTICLE PAR POIDS",

   

    'description': """
        RECHERCHE ARTICLE PAR POIDS
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','product_cmc','stock'],

    # always loaded
    'data': [
        #'security/stock_tracking.xml',
        #'security/ir.model.access.csv',
        'wizard/product_weight_search_wizard_view.xml',
        #'report/stock_tracking_xlsx.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}