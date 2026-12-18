# -*- coding: utf-8 -*-
{
    'name': "CRM CMC",

    'summary': """ CRM CMC """,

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
    'depends': ["base","mail", "crm"],

    # always loaded
    'data': [
        #'security/crm_cmc_security.xml',
        #'security/ir.model.access.csv',
        #'data/crm_cmc_sequence.xml',
        #'views/crm_cmc.xml',
        'views/lead_cmc.xml',
        #'report.xml',
        #'report/report_daily.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}