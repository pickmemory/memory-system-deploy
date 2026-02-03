# SPD 服务采购知识图谱 - Mermaid 格式


```mermaid
graph TB
    subgraph 聚合根层
        A[服务采购前置订单<br/>ServicePurchaseProvisionalOrder]
        B[服务采购订单<br/>ServicePurchase]
    end
    
    subgraph 实体层
        C[前置订单明细<br/>ProvisionalOrderDetail]
        D[前置订单项目<br/>ProvisionalOrderProject]
        E[关联应收单<br/>ProvisionalOrderCredit]
        F[关联应付单<br/>ProvisionalOrderDebt]
        G[采购订单明细<br/>PurchaseDetail]
    end
    
    subgraph 值对象层
        H[服务合同<br/>ServiceContract]
        I[项目<br/>Project]
        J[供应商<br/>Agent]
        K[收货公司<br/>Consignee]
        L[客户<br/>Customer]
        M[公司<br/>Company]
    end
    
    A -->|转换| B
    A -->|包含| C
    A -->|包含| D
    A -->|关联| E
    A -->|关联| F
    B -->|包含| G
    B -.->|供应| J
    B -.->|归属| L
    B -.->|归属| M
    D -->|生成| B
    E -.->|应收自| L
    F -.->|应付给| J
```
