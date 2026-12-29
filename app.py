"""IT Studio tool: local CLI and optional desktop interface."""
import argparse, json, sys
from pathlib import Path
from core import run, write_new
from metadata import TITLE, DESCRIPTION, FIELDS
def invoke(values):
    return run(**values)
def main(argv=None):
    p=argparse.ArgumentParser(description=DESCRIPTION)
    p.add_argument('--gui',action='store_true',help='Open desktop interface')
    p.add_argument('--report',help='Write report to a new JSON file')
    for key,label,kind,required,default in FIELDS:
        p.add_argument('--'+key.replace('_','-'),required=False,default=default,help=label)
    args=p.parse_args(argv)
    if args.gui: return gui()
    vals={k:getattr(args,k) for k,*_ in FIELDS}
    for key,label,kind,required,default in FIELDS:
        if required and not vals[key]: p.error('--'+key.replace('_','-')+' is required')
    try:
        result=invoke(vals)
        if args.report: write_new(args.report,result)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 2 if isinstance(result,dict) and result.get('ok') is False else 0
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print('Error: '+str(e),file=sys.stderr);return 1
def gui():
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    from threading import Thread
    root=tk.Tk(); root.title(TITLE+' — IT Studio'); root.geometry('840x620');root.minsize(630,430)
    style=ttk.Style(root);style.configure('Header.TLabel',font=('Segoe UI',18,'bold'))
    frame=ttk.Frame(root,padding=18);frame.pack(fill='both',expand=True);frame.columnconfigure(1,weight=1)
    ttk.Label(frame,text=TITLE,style='Header.TLabel').grid(row=0,column=0,columnspan=3,sticky='w')
    ttk.Label(frame,text=DESCRIPTION,wraplength=730).grid(row=1,column=0,columnspan=3,sticky='w',pady=(4,14))
    variables={}
    for i,(key,label,kind,required,default) in enumerate(FIELDS,2):
        ttk.Label(frame,text=label+(' *' if required else '')).grid(row=i,column=0,sticky='w',padx=(0,12),pady=4)
        var=tk.StringVar(value=default or '');variables[key]=var
        ttk.Entry(frame,textvariable=var).grid(row=i,column=1,sticky='ew',pady=4)
        if kind in ('file','dir','output'):
            def choose(v=var,k=kind):
                path=(filedialog.askdirectory() if k=='dir' else filedialog.asksaveasfilename() if k=='output' else filedialog.askopenfilename())
                if path:v.set(path)
            ttk.Button(frame,text='Browse…',command=choose).grid(row=i,column=2,padx=(8,0))
    n=len(FIELDS)+2
    status=tk.StringVar(value='Ready — inputs are not modified.')
    log=tk.Text(frame,wrap='none',height=16,font=('Consolas',10));log.grid(row=n+1,column=0,columnspan=3,sticky='nsew',pady=10);frame.rowconfigure(n+1,weight=1)
    sc=ttk.Scrollbar(frame,orient='vertical',command=log.yview);sc.grid(row=n+1,column=3,sticky='ns');log.configure(yscrollcommand=sc.set)
    last=[None]
    def finish(result,error):
        button.configure(state='normal');log.delete('1.0','end')
        if error:status.set('Error');log.insert('end',error)
        else:
            last[0]=result;status.set('Completed — review the report');log.insert('end',json.dumps(result,ensure_ascii=False,indent=2))
    def start():
        vals={k:(v.get() or None) for k,v in variables.items()}
        for k,label,kind,req,default in FIELDS:
            if req and not vals[k]:messagebox.showerror('Missing input',label);return
        button.configure(state='disabled');status.set('Working…')
        def worker():
            try: result=invoke(vals);root.after(0,lambda:finish(result,None))
            except Exception as e:
                msg=str(e);root.after(0,lambda:finish(None,msg))
        Thread(target=worker,daemon=True).start()
    def save():
        if last[0] is None:return
        p=filedialog.asksaveasfilename(defaultextension='.json')
        if p:
            try:write_new(p,last[0]);status.set('Report saved')
            except Exception as e:messagebox.showerror('Save failed',str(e))
    button=ttk.Button(frame,text='Run analysis',command=start);button.grid(row=n,column=0,sticky='w',pady=8)
    ttk.Button(frame,text='Save report as…',command=save).grid(row=n,column=1,sticky='e')
    ttk.Label(frame,textvariable=status).grid(row=n+2,column=0,columnspan=3,sticky='w')
    root.mainloop();return 0
if __name__=='__main__':raise SystemExit(main())
