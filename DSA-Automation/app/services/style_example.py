"""Gold-standard style example for DSA drafts.

This text is added to the Gemini prompts so every generated Java and Python
file follows the exact commenting style of the repository.

Format of every approach:
  1. idea, Time, Space
  2. Example input
  3. DRY RUN TABLE (comment block, above the code)
  4. code with SHORT side comments that carry the real values
"""

JAVA_EXAMPLE = r'''
public class Solution {
    public boolean searchMatrix(int[][] matrix, int target) {
        // Brute Force Approach:
        // Check every row and every column to see if any element equals target.
        // Time Complexity: O(m * n) where m is rows and n is columns.
        // Space Complexity: O(1).
        // Example: matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], target = 3
        //
        // Dry run table:
        // i | j | matrix[i][j] | equals target?
        // 0 | 0 |      1       | no  (1 != 3)
        // 0 | 1 |      3       | yes (3 == 3) -> return true
        int bruteM = matrix.length;               // 3 rows
        int bruteN = matrix[0].length;            // 4 columns
        for (int i = 0; i < bruteM; i++) {        // i = 0
            for (int j = 0; j < bruteN; j++) {    // j = 0 | 1
                if (matrix[i][j] == target) {     // 1==3 F | 3==3 T
                    return true;                  // found at i=0, j=1
                }
            }
        }
        // return false; // would end here if no element matched

        // Optimal Approach:
        // Treat the 2D matrix as one sorted 1D array of size m * n and binary search it.
        // Time Complexity: O(log(m * n))
        // Space Complexity: O(1)
        // Example: matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], target = 3
        //
        // Dry run table (m = 3, n = 4):
        // Iter | l | r  | mid | row,col | value | compare  | action
        //   1  | 0 | 11 |  5  |  1,1    |  11   | 11 > 3   | r = 5 - 1 = 4
        //   2  | 0 |  4 |  2  |  0,2    |   5   |  5 > 3   | r = 2 - 1 = 1
        //   3  | 0 |  1 |  0  |  0,0    |   1   |  1 < 3   | l = 0 + 1 = 1
        //   4  | 1 |  1 |  1  |  0,1    |   3   |  3 == 3  | return true
        int m = matrix.length;                    // 3 rows
        int n = matrix[0].length;                 // 4 columns

        int l = 0;                                // left pointer = 0
        int r = m * n - 1;                        // 3 * 4 - 1 = 11

        while (l <= r) {                          // 0<=11 T | 0<=4 T | 0<=1 T | 1<=1 T
            int mid = l + (r - l) / 2;            // 5 | 2 | 0 | 1

            int row = mid / n;                    // 1 | 0 | 0 | 0
            int col = mid % n;                    // 1 | 2 | 0 | 1

            if (matrix[row][col] == target) {     // 11==3 F | 5==3 F | 1==3 F | 3==3 T
                return true;                      // iteration 4: found
            }
            else if (matrix[row][col] < target) { // 11<3 F | 5<3 F | 1<3 T
                l = mid + 1;                      // iteration 3: l = 1
            }
            else {                                // iteration 1 and 2 land here
                r = mid - 1;                      // 5-1=4 | 2-1=1
            }
        }
        return false;
    }
}
'''

PYTHON_EXAMPLE = r'''
class Solution:
    def searchMatrix(self, matrix, target):
        # Brute Force Approach:
        # Check every row and every column to see if any element equals target.
        # Time Complexity: O(m * n) where m is rows and n is columns.
        # Space Complexity: O(1).
        # Example: matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], target = 3
        #
        # Dry run table:
        # i | j | matrix[i][j] | equals target?
        # 0 | 0 |      1       | no  (1 != 3)
        # 0 | 1 |      3       | yes (3 == 3) -> return True
        brute_m = len(matrix)                     # 3 rows
        brute_n = len(matrix[0])                  # 4 columns
        for i in range(brute_m):                  # i = 0
            for j in range(brute_n):              # j = 0 | 1
                if matrix[i][j] == target:        # 1==3 F | 3==3 T
                    return True                   # found at i=0, j=1
        # return False  # would end here if no element matched

        # Optimal Approach:
        # Treat the 2D matrix as one sorted 1D array of size m * n and binary search it.
        # Time Complexity: O(log(m * n))
        # Space Complexity: O(1)
        # Example: matrix = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], target = 3
        #
        # Dry run table (m = 3, n = 4):
        # Iter | l | r  | mid | row,col | value | compare  | action
        #   1  | 0 | 11 |  5  |  1,1    |  11   | 11 > 3   | r = 5 - 1 = 4
        #   2  | 0 |  4 |  2  |  0,2    |   5   |  5 > 3   | r = 2 - 1 = 1
        #   3  | 0 |  1 |  0  |  0,0    |   1   |  1 < 3   | l = 0 + 1 = 1
        #   4  | 1 |  1 |  1  |  0,1    |   3   |  3 == 3  | return True
        m = len(matrix)                           # 3 rows
        n = len(matrix[0])                        # 4 columns

        l = 0                                     # left pointer = 0
        r = m * n - 1                             # 3 * 4 - 1 = 11

        while l <= r:                             # 0<=11 T | 0<=4 T | 0<=1 T | 1<=1 T
            mid = l + (r - l) // 2                # 5 | 2 | 0 | 1

            row = mid // n                        # 1 | 0 | 0 | 0
            col = mid % n                         # 1 | 2 | 0 | 1

            if matrix[row][col] == target:        # 11==3 F | 5==3 F | 1==3 F | 3==3 T
                return True                       # iteration 4: found
            elif matrix[row][col] < target:       # 11<3 F | 5<3 F | 1<3 T
                l = mid + 1                       # iteration 3: l = 1
            else:                                 # iteration 1 and 2 land here
                r = mid - 1                       # 5-1=4 | 2-1=1

        return False
'''

STYLE_BLOCK = (
    """
==================================================
EXACT CODE STYLE TO COPY (HIGHEST PRIORITY)
==================================================

Below is a real, finished example from the user's repository
(LeetCode 74, Search a 2D Matrix). Your Java and Python output MUST
look like this: same layout, same comment style, same level of detail.
If anything earlier in this prompt conflicts with this section,
THIS SECTION WINS.

THE RULES THIS EXAMPLE FOLLOWS (apply every one to the new problem):

1. ALL approaches live inside the SAME method, one after another,
   in this order: Brute Force first, then Better (only if it truly
   exists), then Optimal last.

2. Each approach starts with a comment block, in EXACTLY this order:
   a) "Brute Force Approach:" / "Better Approach:" / "Optimal Approach:"
   b) one or two plain lines explaining the idea
   c) "Time Complexity: ..."
   d) "Space Complexity: ..."
   e) "Example: <the concrete input>" line
   f) a DRY RUN TABLE written as comment lines, directly above the code

3. Choose ONE small concrete example for the current problem and use
   it in the table and in the side comments of every approach.
   Copy the same "Example: ..." line above each approach.

4. The dry run table has one row per iteration. Columns are the loop
   variable(s), the values that change (pointers, sums, computed values),
   the comparison with its true/false result, and the action taken.
   Keep the table narrow (use short column names) and trace EVERY
   iteration until the algorithm ends for the example.

5. Variables of the brute-force approach get a "brute" prefix in Java
   (bruteM, bruteN) and "brute_" in Python (brute_m, brute_n), so they
   do not clash with the optimal approach's variables.

6. When an earlier approach would end with a final fall-through return
   that stops the method before the next approach runs, write that
   return as a COMMENTED-OUT line with a short explanation
   (see "// return false; // would end here ...").
   A return inside a loop or condition stays active.

7. Every meaningful line of code has a SHORT trailing comment on the
   SAME line (about 40 characters, never more than 60) that carries
   the REAL values from the dry run:
   - declarations: "// 3 rows"
   - pointers: "// 3 * 4 - 1 = 11"
   - loops: "// i = 0 | 1 | 2"
   - computed values: "// 5 | 2 | 0 | 1"  (one value per iteration)
   - conditions: "// 11==3 F | 5==3 F | 1==3 F | 3==3 T"
   - updates: "// 5-1=4 | 2-1=1"
   - returns: "// iteration 4: found"
   Separate iterations with " | ". Do NOT write the words "Iteration 1:",
   "Iteration 2:" on every line; the table already names the iterations.
   If a comment would be longer than 60 characters, shorten it and let
   the table carry the detail.

8. Align the trailing comments in one column (same indentation) for the
   whole approach, as in the example.

9. Keep blank lines between logical blocks exactly as the example does.

10. Do not add generic comments like "// loop through array". Every
    comment shows real values from the example dry run.

11. SIMULATE the algorithm step by step on your chosen example before
    writing the table and comments. The table and the side comments
    MUST agree with each other and with the real code. Every number
    must be correct. Never guess a value.

12. Python must use the same structure and the SAME wording in its
    comments (with # instead of //, True/False instead of true/false,
    // for integer division). It is NOT a shorter version of Java.

13. Code must be complete and runnable: the required class and method
    from the LeetCode signature, proper indentation, real newlines.

14. Do not copy this example's problem content. Copy only its STYLE and
    LAYOUT, applied to the problem you were asked about.

----- JAVA STYLE EXAMPLE START -----
""" + JAVA_EXAMPLE + """
----- JAVA STYLE EXAMPLE END -----

----- PYTHON STYLE EXAMPLE START -----
""" + PYTHON_EXAMPLE + """
----- PYTHON STYLE EXAMPLE END -----
"""
)
