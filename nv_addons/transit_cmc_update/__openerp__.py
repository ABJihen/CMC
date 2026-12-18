# -*- coding: utf-8 -*-
{
    'name': "FACTURES GLOBALES",

    'summary': """
        ajout numéro factures et date dans facture globale""",

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['transit_cmc'],

    # always loaded
    'data': [ 
        'views/transit_cmc_view.xml',
        'views/mrp_bom_view.xml',
        'views/report_factureglobalepartner.xml',
        'views/report_factureglobaletransit.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}