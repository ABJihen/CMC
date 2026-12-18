#!/usr/bin/env python2
# -*- coding: utf-8 -*-
#
#  hr_employee.py
#  


from openerp.osv import fields, osv
from openerp.tools.translate import _
import openerp.addons.decimal_precision as dp
from openerp import models, fields, api

class hr_employee(models.Model):
    _inherit = "hr.employee"

    @api.model
    @api.multi
    def _calculate_total_loan(self):
        loan_ids = self.env['hr.loan'].search([('employee_id','=',self.id)])

        if not loan_ids:
            self.total_loan=0.0
        else:
            self._cr.execute( 'SELECT SUM(balance) '\
                'FROM hr_loan '\
                'WHERE employee_id = %s '\
                'AND state != %s',
                 (self.id, 'paid'))
            result = dict(self._cr.dictfetchone())
            self.total_loan=result['sum']

    @api.model
    @api.multi
    def _compute_loans(self):
        count = 0
        loan_ids = self.env['hr.loan'].search([('employee_id','=',self.id)])
        for loan in loan_ids:
            count +=1
        self.loan_count = count


    loan_count = fields.Integer(string="Loan Count", compute = '_compute_loans')
    loan_ids= fields.One2many("hr.loan", "employee_id", "Loans")
    total_loan= fields.Float(compute='_calculate_total_loan', method=True, string='Total Pending Loans', digits_compute=dp.get_precision('Payroll'), help="Sum of all loans of employee.")


