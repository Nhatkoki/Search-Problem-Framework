"""Quản lý và chạy các thuật toán tìm kiếm đã đăng ký."""

from search_framework.algorithms.base import SearchAlgorithm


class SearchSolver[P, R]:
    """Điều phối việc chạy một hoặc nhiều thuật toán trên cùng bài toán."""

    def __init__(self) -> None:
        """Khởi tạo bộ điều phối với danh sách thuật toán rỗng."""
        self._algorithms: list[SearchAlgorithm[P, R]] = []

    @property
    def algorithms(self) -> list[SearchAlgorithm[P, R]]:
        """Trả về bản sao danh sách để bên ngoài không sửa trạng thái nội bộ."""
        return self._algorithms.copy()

    def add_algorithm(self, algo: SearchAlgorithm[P, R]) -> None:
        """Đăng ký thuật toán dùng trong các lần so sánh."""
        self._algorithms.append(algo)

    def run(self, problem: P, algo: SearchAlgorithm[P, R]) -> R:
        """Chạy thuật toán được chỉ định trên bài toán và trả về kết quả."""
        return algo.solve(problem)

    def compare(self, problem: P) -> list[R]:
        """Chạy lần lượt các thuật toán đã đăng ký trên cùng bài toán."""
        return [self.run(problem, algo) for algo in self._algorithms]
