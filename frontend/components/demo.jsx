"use client";
import {useState} from "react";
import {StorePreview} from "./store-preview";
export default function Demo({store}){const [mobile,setMobile]=useState(false);return <><div className="demo-toolbar"><div role="group" aria-label="اندازه پیش‌نمایش" className="filter-list"><button aria-pressed={!mobile} onClick={()=>setMobile(false)}>دسکتاپ</button><button aria-pressed={mobile} onClick={()=>setMobile(true)}>موبایل</button></div><span className="tiny">پیش‌نمایش مفهومی، نه فروشگاه متصل به سرور</span></div><div className={"demo-frame "+(mobile?"demo-mobile":"")}><StorePreview store={store} large/></div></>}
