# -*- coding: utf-8 -*-
from openerp.osv import osv

class indicator_turnover_insurance(osv.osv):
    _inherit = 'indicator.turnover.insurance'

    def print_turnover_report(self, cr, uid, ids, context=None):
     
        if context is None:
            context = {}
        return self.pool.get('report').get_action(
            cr, uid, ids,
            'report_limite_credit.report_turnover_insurance',
            context=context
        )

indicator_turnover_insurance()
