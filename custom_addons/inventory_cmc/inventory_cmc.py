# -*- coding: utf-8 -*-

from openerp import models, fields, api, _ 
from tempfile import TemporaryFile
from openerp.osv import osv
import base64
import csv
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import warnings

class stock_inventory_line(models.Model):
    _inherit = "stock.inventory.line"    
    categ_id =  fields.Many2one(related='product_id.categ_id',readonly=True , string='Category', store=True)
    loc_rack =  fields.Char(related='product_id.loc_rack',  string='Rack',store=True)
    loc_row =  fields.Char(related='product_id.loc_row',  string='Row',store=True)
    loc_case =  fields.Char(related='product_id.loc_case', string='Case', store=True)

class stock_inventory(models.Model):
    _name = "stock.inventory"   
    _inherit = ['stock.inventory', 'mail.thread']
    _track = {
    }
    

    state = fields.Selection( (('draft', 'Draft'), ('cancel','Cancelled'), ('confirm','Confirmed'), ('done', 'Done')), 'Status', readonly=True, select=True, track_visibility='onchange')
    categ_id = fields.Many2one('product.category', string='Product Category', )
    loc_rack = fields.Char(string='Rack', size=16)
    loc_row = fields.Char(string='Row', size=16)
    loc_case = fields.Char(string='Case', size=16)
    
    def _get_inventory_lines(self, cr, uid, inventory, context=None):
        location_obj = self.pool.get('stock.location')
        product_obj = self.pool.get('product.product') 
        categ_obj=self.pool.get('product.category')
        inventory_line_obj = self.pool.get('stock.inventory.line')
        product_tmpl_obj=self.pool.get('product.template')
        
        vals = [] 
        param=[]
        product_ids={}
        
        if inventory.categ_id: 
            categ_ids = categ_obj.search(cr, uid, [('parent_id','child_of', [inventory.categ_id.id])], context=context)
            param.append(('categ_id', 'in', categ_ids))
        if inventory.loc_rack:
            param.append(('loc_rack', '=ilike', inventory.loc_rack))
        if inventory.loc_row:
            param.append(('loc_row', '=', inventory.loc_row))
        if inventory.loc_case:
            inventory.append(('loc_case', '=', inventory.loc_case))
        if(param):
            product_templ_ids=product_tmpl_obj.search(cr, uid, param, order="id", context=context)
            product_ids= product_obj.search(cr, uid, [('product_tmpl_id', 'in', product_templ_ids)], order="id", context=context)  
                             
        for product_id in product_ids:
            inventory_line_id= inventory_line_obj.search(cr,uid,[('inventory_id','=',inventory.id),('product_id','=',product_id)], context=context)
            if  len(inventory_line_id)<1:
                product = product_obj.browse(cr, uid,product_id,context=context)
                inv_line={
                        'inventory_id':inventory.id,
                        'location_id':inventory.location_id.id,
                        'product_id':product.id,
                        'product_uom_id':product.uom_id.id,
                        'theoretical_qty':product.qty_available,
                        'prod_lot_id':False,
                        'package_id':False,
                        'partner_id':False,
                        }
                vals.append(inv_line)               
                
        location_ids = location_obj.search(cr, uid, [('id', 'child_of', [inventory.location_id.id])], context=context)
        domain = ' location_id in %s'
        args = (tuple(location_ids),)
        if inventory.partner_id:
            domain += ' and owner_id = %s'
            args += (inventory.partner_id.id,)
        if inventory.lot_id:
            domain += ' and lot_id = %s'
            args += (inventory.lot_id.id,)
        if inventory.product_id:
            domain += ' and product_id = %s'
            args += (inventory.product_id.id,)
        if inventory.package_id:
            domain += ' and package_id = %s'
            args += (inventory.package_id.id,)  

        cr.execute('''
           SELECT product_id, sum(qty) as product_qty, location_id, lot_id as prod_lot_id, package_id, owner_id as partner_id
           FROM stock_quant WHERE''' + domain + '''
           GROUP BY product_id, location_id, lot_id, package_id, partner_id
        ''', args)        
        if(not param):
            for product_line in cr.dictfetchall():
                #replace the None the dictionary by False, because falsy values are tested later on
                for key, value in product_line.items():
                    if not value:
                        product_line[key] = False
                product_line['inventory_id'] = inventory.id
                product_line['theoretical_qty'] = product_line['product_qty']
                if product_line['product_id']:
                    product = product_obj.browse(cr, uid, product_line['product_id'], context=context)
                    product_line['product_uom_id'] = product.uom_id.id
                vals.append(product_line)
        return vals

   
    @api.multi
    def action_import(self):

        """Open the import inventory wizard"""
       # ctx=self.with_context(active_id= self.id)
        return {
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'import.inventory',
            'type': 'ir.actions.act_window',
            'target': 'new',
            
           
        }


class import_inventory(models.TransientModel):
    """ Delivery Import """
    _name = "import.inventory"
    
    data= fields.Binary('File', required=True)
        
        
    @api.multi
    def _detect_delimiter(self,csvFile):        
        header = csv.reader(csvFile, delimiter='\t', quotechar=' ')
        
        for row in header:
            #print'row============row',row
            if ';' in row[0]:
                return ";"
            if ',' in row[0]:
                return ","
     
        return ","    

    @api.multi
    def import_inventory(self):

        inventory_obj_pool = self.env['stock.inventory']
        inventory_line_obj = self.env['stock.inventory.line']
        product_object = self.env['product.product']
        warning=""

        if self.env.context.has_key('active_id'):
            inventory_obj = inventory_obj_pool.browse(self.env.context['active_id'])        

        if inventory_obj.state == 'done':
            raise osv.except_osv(_('Error'), _('Inventory in Done State.'))

        try:
            #defin delimeter
            fileobj = TemporaryFile('w+')
            fileobj.write(base64.decodestring(self.data)) 
            fileobj.seek(0)
            delim=self._detect_delimiter(fileobj) 
            message=''
            #import data
            file = TemporaryFile('w+')
            file.write(base64.decodestring(self.data))
            file.seek(0)
            reader = csv.reader(file, delimiter=delim, quotechar=' ')
            for row in reader:
                row[0]=row[0].strip('"')
                row[1]=row[1].strip('"')
                if row[0]!='barcode' and row[0]!='Code ArTicle' and row[0]!='':
                    product_ids=product_object.search([('baracode_cmc','=',row[0])])
                    if(not len(product_ids)):
                        product_ids=product_object.search([('baracode_cmc','=',row[0])])
                        #product_ids=product_object.search([('baracode_cmc','=',int(row[0]))])
                        
                    if(not len(product_ids)):
                        code = '0' + row[0]
                        product_ids=product_object.search([('baracode_cmc','=',code)])

                    if (not len(product_ids)):
                        message=message+'--' + row[0]

                    inventory_line= inventory_line_obj.search([('inventory_id','=',inventory_obj.id),('product_id','in',product_ids.ids)])
                    if inventory_line:
                        inventory_line.write({'product_qty': float(row[1])})
                    else:
                        for product in product_ids:
                            stock_move_details = {
                                'inventory_id': inventory_obj.id,
                                'location_id': inventory_obj.location_id.id,
                                'product_id': product.id,
                                'product_uom_id': product.uom_id.id,
                                'product_qty': float(row[1]),
                                'prod_lot_id': False,
                                'state': 'draft',
                            }
                            inventory_line_obj.create(stock_move_details)
                        # for line in inventory_obj.line_ids:
                        #     if row[0] !=line.product_id.baracode_cmc :
                        #         warning = warning + _("barcode not exist in rack %s \n") % row[0]
                        #         break

        finally:
            fileobj.close()

            if message !="":
                self.env.cr.commit()
                raise Warning(_(message) )

        return True



