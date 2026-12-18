# -*- coding: utf-8 -*-
{
    'name': "Fiche Technique",

    'summary': """
       add some field""",

    'description': """
        , ..
    """,

    'author': "Christine Confection",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ["product"],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'templates.xml',
        'report.xml',
        'views/fiche_technique_view.xml',
        'views/report_fichetechnique.xml',
        'views/layout.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}