from openerp import models, tools, fields, api, _
import openerp.addons.decimal_precision as dp
from datetime import date

class wizard_salesman_ca_evolution(models.TransientModel):
    _name = 'wizard.salesman.ca.evolution'
    _description = 'Salesman CA Evolution'

    salesman= fields.Many2one('res.partner',string='Salesman',domain=[('salesman','=','True')])
    from_date = fields.Date('From')
    to_date = fields.Date('To')
    ca_currency = fields.Selection([('tnd','Dinars'),('eur','Euros')])


    @api.multi
    def action_open_window(self):
        domain = []
        if (self.from_date):
            domain.append(('date','>=',self.from_date))
        if (self.to_date):
            domain.append(('date','<=',self.to_date))
        if (self.salesman):
            domain.append(('salesman_id','=',self.salesman.id))


        return {
            'name': _('Salesman CA Evolution'),
            'view_type': 'graph',
            'view_mode': 'graph',
            'res_model':'salesman.ca.evolution',
            'domain': domain,
            'type': 'ir.actions.act_window',
            'Target': 'menu' ,
            'view_id': False,
            'search_view_id': False,
        }
    @api.multi
    def xls_export(self):

        self.ensure_one()
        data = {}
        data['ids'] = self.env.context.get('active_ids', [])
        data['model'] = self.env.context.get('active_model', 'ir.ui.menu')
        data['form'] = self.read()
        if self._context.get('xls_export')==1:
            return {
                        'type': 'ir.actions.report.xml',
                        'report_name': 'indicators.salesman_ca_categ_evolution_xls',
                        'datas': data,
                    }
        elif (self._context.get('xls_export')==2):

            return {
                        'type': 'ir.actions.report.xml',
                        'report_name': 'indicators.salesman_ca_evolution_xls',
                        'datas': data,
            }





class salesman_ca_evolution(models.Model):
    _name = "salesman.ca.evolution"
    _description = "Salesman CA Evolution"
    _auto = False



    id = fields.Integer('ID')
    quarter = fields.Char('Quarter')
    nb_customer = fields.Integer('NB customer')
    ca_value = fields.Float('CA',digits=dp.get_precision('Account'))
    salesman_id = fields.Many2one('res.partner','Salesman')
    classe_id = fields.Many2one('product.category', 'Product Classe')

    def init(self, cr):
        tools.drop_view_if_exists(cr, 'salesman_ca_evolution')
        cr.execute("""
           CREATE OR REPLACE view salesman_ca_evolution AS (
                  SELECT
                        min(id) as id,
                        ('T'||EXTRACT(QUARTER FROM date)||'/'||EXTRACT(YEAR FROM date) ) as quarter,
                        count(DISTINCT(partner_id)) as nb_customer,
                        salesman_id as salesman_id,
                        product_classe_id as classe_id,
                        sum(turnover) as ca_value

                  FROM
                        report_salesman_user_categ_turnover_null

                  WHERE
                        date>=%s
                  GROUP BY
                        ('T'||EXTRACT(QUARTER FROM date)||'/'||EXTRACT(YEAR FROM date) ),
                        salesman_id,
                        product_classe_id


        )


        """,((str((date.today().year)-1)+'-01-01'),))


