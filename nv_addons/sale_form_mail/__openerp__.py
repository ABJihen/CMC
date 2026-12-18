# -*- coding: utf-8 -*-
{
    'name': "Fiche de vente par mail",

    'summary': """
        Fiche de vente par mail""",


    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'sale_form','product_cmc','partner_cmc','partner_risk_insurance'],

    # always loaded
    'data': [
        'views/sale_order_line_template.xml',
        'views/sale_form_view.xml',
       
    ],
    # only loaded in demonstration mode
    'demo': [
       
    ],
}