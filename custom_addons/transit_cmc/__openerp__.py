# -*- coding: utf-8 -*-
{
    'name': "transit_cmc",

    'summary': """
        état facture global pour transit""",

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
    'depends': ['base','account','partner_cmc','product_cmc'],

    # always loaded
    'data': [ 
        'security/transit_cmc_security.xml',
        #'security/ir.model.access.csv',
        'templates.xml',
        'report.xml',
        'views/transit_cmc_view.xml',
        'views/report_factureglobaletransit.xml',
        'views/report_factureglobalepartner.xml',
        'views/comparative_report_template.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}