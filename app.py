
import streamlit as st
import sympy as sp

st.set_page_config(page_title="LAUC SmartSolve", page_icon="🧮", layout="wide")

# THEME
st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#071426,#0b1e35,#102b45);color:white}
[data-testid="stSidebar"] {background:#08182b}
h1,h2,h3 {color:#67e8f9!important}
[data-testid="stMetric"] {background:#102b45;padding:15px;border-radius:12px}
.stButton>button {background:#0891b2;color:white;border-radius:10px}
</style>
""", unsafe_allow_html=True)

# FUNCTIONS
def matrix_input(label, example="1,2;3,4"):
    st.subheader(label)
    st.caption("Use commas (,) between elements and semicolons (;) between rows.")
    st.code(example.replace(";", ";\n"))
    return st.text_input("Enter matrix", example)

def matrix(text):
    rows = text.strip().split(";")
    if not text.strip() or any(not r.strip() for r in rows):
        raise ValueError("Matrix cannot be empty.")
    data = []
    for row in rows:
        values = row.split(",")
        if any(not x.strip() for x in values):
            raise ValueError("Check your commas and matrix values.")
        data.append([sp.sympify(x.strip()) for x in values])
    if len({len(r) for r in data}) != 1:
        raise ValueError("Every row must have the same number of elements.")
    return sp.Matrix(data)

def show(title, value):
    st.subheader(title)
    st.latex(sp.latex(value))

def equations(text):
    eqs = []
    for line in text.strip().splitlines():
        if line.strip():
            if "=" not in line:
                raise ValueError("Use '=' in every equation.")
            a, b = line.split("=", 1)
            eqs.append(sp.Eq(sp.sympify(a), sp.sympify(b)))
    if not eqs:
        raise ValueError("Enter equations.")
    variables = sorted(set().union(*(e.free_symbols for e in eqs)), key=str)
    A, B = sp.linear_eq_to_matrix(eqs, variables)
    return A, B, variables

def solve(A, B, variables):
    show("Coefficient Matrix", A)
    show("Constant Matrix", B)
    show("Augmented Matrix", A.row_join(B))
    show("RREF", A.row_join(B).rref()[0])

    ra, rab = A.rank(), A.row_join(B).rank()
    st.write("Rank of A:", ra)
    st.write("Rank of Augmented Matrix:", rab)

    if ra != rab:
        st.error("No solution.")
    elif ra == A.cols:
        st.success("Unique solution.")
    else:
        st.success("Infinitely many solutions.")

    for solution in sp.linsolve((A, B), variables):
        for v, x in zip(variables, solution):
            st.latex(f"{sp.latex(v)} = {sp.latex(x)}")

# SIDEBAR
st.sidebar.title("🧮 LAUC SmartSolve")
page = st.sidebar.radio("Choose Module", [
    "Dashboard", "Matrix Calculator", "Linear Equations",
    "Vector & Eigenvalues", "About"
])

# DASHBOARD
if page == "Dashboard":
    st.title("LAUC SmartSolve")
    st.subheader("Smart Linear Algebra Calculator")
    st.write("Solve Unit I Linear Algebra problems easily.")
    a, b, c = st.columns(3)
    a.metric("Modules", "3")
    b.metric("Matrix Tools", "10+")
    c.metric("Unit", "I")
    st.info("Matrix Operations | Linear Equations | Vectors & Eigenvalues")

# MATRIX CALCULATOR
elif page == "Matrix Calculator":
    st.title("📊 Matrix Calculator")
    a = matrix_input("Matrix A")
    op = st.selectbox("Operation", [
        "Transpose", "Determinant", "Inverse", "Rank", "Trace",
        "REF", "RREF", "Addition", "Subtraction", "Multiplication"
    ])

    b = matrix_input("Matrix B", "5,6;7,8") if op in [
        "Addition", "Subtraction", "Multiplication"
    ] else None

    if st.button("Calculate"):
        try:
            A = matrix(a)

            if op == "Transpose":
                show("Transpose", A.T)
            elif op == "Determinant":
                if A.rows != A.cols:
                    st.error("Enter a square matrix.")
                else:
                    st.success(f"Determinant = {A.det()}")
            elif op == "Inverse":
                if A.rows != A.cols:
                    st.error("Enter a square matrix.")
                elif A.det() == 0:
                    st.error("Inverse does not exist.")
                else:
                    show("Inverse", A.inv())
            elif op == "Rank":
                st.success(f"Rank = {A.rank()}")
            elif op == "Trace":
                if A.rows != A.cols:
                    st.error("Trace requires a square matrix.")
                else:
                    st.success(f"Trace = {A.trace()}")
            elif op == "REF":
                show("REF", A.echelon_form())
            elif op == "RREF":
                show("RREF", A.rref()[0])
            else:
                B = matrix(b)
                if op in ["Addition", "Subtraction"] and A.shape != B.shape:
                    st.error("Both matrices must have the same dimensions.")
                elif op == "Multiplication" and A.cols != B.rows:
                    st.error("Columns of A must equal rows of B.")
                else:
                    result = A+B if op == "Addition" else A-B if op == "Subtraction" else A*B
                    show("Result", result)

            st.markdown("---")
            x, y, z = st.columns(3)
            x.metric("Rows", A.rows)
            y.metric("Columns", A.cols)
            z.metric("Rank", A.rank())

        except Exception as e:
            st.error(f"Input error: {e}")

# LINEAR EQUATIONS
elif page == "Linear Equations":
    st.title("📐 Linear Equation Solver")
    mode = st.radio("Choose Mode", ["Solve Equations", "Matrix to Equations"])

    if mode == "Solve Equations":
        st.caption("Enter one equation per line.")
        st.code("2*x+3*y=8\nx-y=1")
        text = st.text_area("Equations", "2*x+3*y=8\nx-y=1")
        if st.button("Solve"):
            try:
                A, B, v = equations(text)
                solve(A, B, v)
            except Exception as e:
                st.error(str(e))

    else:
        a = matrix_input("Coefficient Matrix A", "2,3;1,-1")
        b = matrix_input("Constant Matrix B", "8;1")
        if st.button("Convert"):
            try:
                A, B = matrix(a), matrix(b)
                if B.cols != 1 or A.rows != B.rows:
                    st.error("B must have one column and the same number of rows as A.")
                else:
                    variables = sp.symbols(f"x1:{A.cols+1}")
                    for i in range(A.rows):
                        lhs = sum(A[i,j]*variables[j] for j in range(A.cols))
                        show("Equation", sp.Eq(lhs, B[i,0]))
            except Exception as e:
                st.error(str(e))

# VECTORS AND EIGENVALUES
elif page == "Vector & Eigenvalues":
    st.title("🔢 Vector & Eigenvalue Tools")
    mode = st.selectbox("Choose Tool", [
        "Linear Dependence", "Eigenvalues & Eigenvectors",
        "Linear Transformation"
    ])

    if mode == "Linear Dependence":
        a = matrix_input("Enter Vectors", "1,2;2,4")
        if st.button("Check"):
            try:
                A = matrix(a)
                if A.rank() == A.rows:
                    st.success("Linearly Independent")
                else:
                    st.warning("Linearly Dependent")
                st.write("Rank:", A.rank())
            except Exception as e:
                st.error(str(e))

    elif mode == "Eigenvalues & Eigenvectors":
        a = matrix_input("Enter Square Matrix", "2,1;1,2")
        if st.button("Calculate"):
            try:
                A = matrix(a)
                if A.rows != A.cols:
                    st.error("Enter a square matrix.")
                else:
                    show("Characteristic Polynomial", A.charpoly().as_expr())
                    st.subheader("Eigenvalues")
                    for v, m in A.eigenvals().items():
                        st.write(f"Eigenvalue: {v}, Multiplicity: {m}")
                    st.subheader("Eigenvectors")
                    for v, m, vectors in A.eigenvects():
                        st.write(f"Eigenvalue: {v}")
                        for vec in vectors:
                            show("Eigenvector", vec)
            except Exception as e:
                st.error(str(e))

    else:
        a = matrix_input("Transformation Matrix A", "1,2;3,4")
        v = matrix_input("Vector V", "1;2")
        if st.button("Transform"):
            try:
                A, V = matrix(a), matrix(v)
                if V.cols != 1:
                    st.error("Enter the vector in one column.")
                elif A.cols != V.rows:
                    st.error("Matrix columns must equal vector rows.")
                else:
                    show("A × V", A*V)
            except Exception as e:
                st.error(str(e))

# ABOUT
elif page == "About":
    st.title("📘 About Project")
    st.write("""
    **Project:** LAUC SmartSolve

    **Developer:** Jay Shewale(126B1E258),
                   Rudra Bajare(126B1E260),  
                   Vinit Lokhande(126B1E254)
    **Branch:** E&TC

    **Subject:** Linear Algebra and Univariate Calculus

    **Unit:** I

    **Technology:** Python, Streamlit and SymPy
    """)
    st.success("Designed for Learning")

st.markdown("---")
st.caption("LAUC SmartSolve | Unit I")
