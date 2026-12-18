# -*- coding: utf-8 -*-
{
    'name': "TRANSIT LIST BLS UPDATED",

    'description': """
        TRANSIT LIST BLS UPDATED
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','transit_cmc'],

    # always loaded
    'data': [ 
        'report.xml',
        'views/transit_view.xml',
        'views/report_listbls.xml',
        'views/report_listbls_states.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}