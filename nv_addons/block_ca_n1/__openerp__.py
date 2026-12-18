# -*- coding: utf-8 -*-
{
    'name': "BLOCK/DEBLOCK CREDIT OVER CA N-1",

    'summary': """
       """,

    'description': """
       
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock_picking_approval_cmc','partner_cmc','partner_risk_insurance','block_ca'],

    # always loaded
    'data': [
        'security/stock_picking_security.xml',
        #'views/res_partner_view.xml',
        'views/stock_picking_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}