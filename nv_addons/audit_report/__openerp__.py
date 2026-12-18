# -*- coding: utf-8 -*-
{
    'name': "Audit Reporting",


    'description': """
        Audit Reporting, ..
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Reporting',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base',"report",'decimal_precision','report_xlsx'],

    # always loaded
    'data': [
        'views/reporting_view.xml',
        'views/margin_report_wizard_view.xml', 
        
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}