# -*- coding: utf-8 -*-
{
    'name': "SAV CMC",

    'summary': """ SAV CMC """,

    'description': """
        Fiche intervention pour les techniciens
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ["base","mail",'sale_form'],

    # always loaded
    'data': [
        'security/sav_cmc_security.xml',
        'security/ir.model.access.csv',
        'data/sav_cmc_sequence.xml',
        'data/sav_data.xml',
        'views/sav_cmc.xml',
        'report/report.xml',
        'report/report_technical_intervention.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}