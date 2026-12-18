# -*- coding: utf-8 -*-
{
    'name': "DOMICILIATION AUTO CLIENT NR TITRE EXPORT",

    'summary': """
        DOMICILIATION AUTO CLIENT NR TITRE EXPORT
        """,

   

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','account_invoice_cmc','transit_titre','partner_cmc'],

    # always loaded
    'data': [
        
        'views/res_partner_view.xml',
        'views/security.xml',
        'views/transit_titre_view.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}