
from app.database import initialize_db
from app.ai_processor import extract_task_details
from app.task_manager import add_task, view_tasks, complete_task, delete_task
from app.scheduler import start_scheduler


def create_task():
    print("\n--- Create New Task ---")

    user_input = input("Enter your task: ")

    try:
        task_details = extract_task_details(user_input)

        add_task(
            title=task_details["title"],
            description=task_details["description"],
            due_date=task_details["due_date"],
            due_time=task_details["due_time"]
        )

        print("\nTaskPilot AI understood your task:")
        print(f"Title: {task_details['title']}")
        print(f"Date: {task_details['due_date']}")
        print(f"Time: {task_details['due_time']}")

    except ValueError as error:
        print(f"\nError: {error}")


def main():

    # Initialize database
    initialize_db()

    # Start automatic reminder scheduler
    start_scheduler()

    while True:

        print("\n========== TASKPILOT AI ==========")
        print("1. Create Task")
        print("2. View Tasks")
        print("3. Complete Task")
        print("4. Delete Task")
        print("5. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            create_task()

        elif choice == "2":
            view_tasks()

        elif choice == "3":
            task_id = int(input("Enter Task ID to complete: "))
            complete_task(task_id)

        elif choice == "4":
            task_id = int(input("Enter Task ID to delete: "))
            delete_task(task_id)

        elif choice == "5":
            print("Thank you for using TaskPilot AI!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
