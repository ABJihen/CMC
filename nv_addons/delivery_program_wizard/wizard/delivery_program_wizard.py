from openerp import api, fields, models, _
import logging
_logger = logging.getLogger(__name__)


class stock_picking(models.Model):
    _inherit = "stock.picking"

    programed = fields.Boolean('Programed')
    program_id = fields.Many2one('carrier.program.wizard')
    
class res_partner(models.Model):
    _inherit = "res.partner"

    deliveryman = fields.Boolean('Livreur')

class carrier_program_wizard(models.Model):
    _name = 'carrier.program.wizard'
    _description = "Carrier Program"
   
    
    partner_id = fields.Many2one('res.partner', string='Name of deliverer', required=True)
    date = fields.Datetime(string="Delivery Date", required=True)
    date_program = fields.Date(string='Date Program')
    region = fields.Many2one('res.country.state', string='Region')
    type_program = fields.Selection([('Counter', 'Counter'), ('quick_post', 'Quick post'), ('louage', 'Louage'), ('delivery', 'Delivery')], string='Type program')
    picking_ids = fields.One2many('stock.picking',  'program_id', copy=False)
    

    @api.multi
    def bulk_verify(self):
        picks=''
        pick=[]
        #_logger.info("bulk_verify %s", self)
        records=self.env['stock.picking'].search([('id', 'in',self.ids)])
        for record in records:
            #_logger.info("bulk_verify %s", record.id)
            #_logger.info("bulk_verify %s", record.programed)
            record.write({'programed':True})
            #_logger.info("bulk_verify %s", record.programed)
        
    
    @api.one
    @api.onchange('date','region')
    def onchange_scheduled(self):
        for rec in self:
            domain=[('date_done', '>=',rec.date),('state', '=','done'),('picking_type_code', '=','outgoing'),('carrier_program_ids','=',False)]
            if self.region:
                domain.append(('state_id', '=',self.region.id))
            obj = self.env['stock.picking'].search(domain)
            #_logger.info("obs %s", obj.ids)
            for ob in obj:
                if ob.programed==True:
                    ob.write({'programed':False})                  
            self.picking_ids= [(6, 0, obj.ids)]
    
    @api.multi
    def affect_program(self):
        picks=[]
        #_logger.info("vals 0- %s", self.picking_ids)  
        vals= {'type_program': self.type_program, 
               'region': self.region and self.region.id or False,  
               'date_program': self.date_program, 
               'date': self.date, 
               'partner_id': self.partner_id.id, 
               'picking_ids': [[6, False, picks]]}                  
        for picking in self.picking_ids:
            if picking.programed:
                picks.append(picking.id)
        
        if len(picks):
            #_logger.info("pickings 1- %s", picks)  
            vals['picking_ids']=[[6, False, picks]]
        else:
            #_logger.info("pickings 2- %s", self.picking_ids.ids) 
            vals['picking_ids']=[[6, False, self.picking_ids.ids]]        
        
        #_logger.info("vals 2- %s", vals)                
        
        record=self.env['carrier.program'].create(vals)
        #_logger.info("record - %s", record) 
        
        form_id = self.env.ref('delivery_carrier.view_carrier_program_form').id
        tree_id = self.env.ref('delivery_carrier.view_carrier_program_tree').id
        
        context = self._context.copy()
        return {
                   'name': _('Carrier Program'),
                   'view_type': 'form',
                   'res_model': 'carrier.program',
                   'view_id': False,
                   'domain':"[('id', '=',%s)]" %(record.id),
                   'context': context,
                   'views': [(tree_id, 'tree'),(form_id, 'form')],
                   'type': 'ir.actions.act_window',
                   'target': 'current',
                   'nodestroy': True
               }  
   

   

    






